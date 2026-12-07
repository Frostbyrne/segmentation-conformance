#!/usr/bin/env python3
"""Driver: run every registered segmentation harness against the Unicode
break conformance tests and summarise.

    python3 -I driver/run.py                     # all impls, all kinds, all versions
    python3 -I driver/run.py --impl 'icu*' --kinds grapheme,word
    python3 -I driver/run.py --versions native,latest
    python3 -I driver/run.py --summary-only      # rebuild results/SUMMARY.md

Harnesses are registered in harness/<dir>/impls.json:
    {"impls": [{"name": "...", "cmd": ["{dir}/bin", "arg"], "env": {...},
                "timeout_s": 120, "batch": 2000}]}
"{dir}" expands to the harness directory, "{root}" to the project root.

Per impl the test file matching its *reported* Unicode version ("native") is
the conformance verdict; failures against other versions are version skew, not
bugs.  The pass rate against the newest version is reported separately as
"currency".  Categories per case: PASS, MISMATCH (tagged with the rules that
decided the disagreeing positions), ERROR (harness returned "err:..." or a
malformed answer), CRASH (process died / garbage), TIMEOUT.

Outputs (results/):
    <impl>.jsonl          non-PASS cases, capped per (kind, version)
    <impl>.summary.json   counts + per-rule tallies
    SUMMARY.md            pass-rate matrices across all impls
"""
from __future__ import annotations

import argparse
import fnmatch
import glob
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from oracle.breaktest import KINDS, LABELS, load, versions  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
LOGS = os.path.join(RESULTS, "logs")
MAX_BATCH = 10000


def vkey(v):
    return tuple(int(x) for x in v.split("."))


def normalize_version(s):
    if not s:
        return None
    m = re.search(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", str(s))
    if not m:
        return None
    return f"{int(m.group(1))}.{int(m.group(2) or 0)}.{int(m.group(3) or 0)}"


def resolve_native(reported, avail):
    """-> (version to use, how it matched)"""
    v = normalize_version(reported)
    if v is None:
        return avail[-1], "unknown->latest"
    if v in avail:
        return v, "exact"
    lower = [a for a in avail if vkey(a) <= vkey(v)]
    if lower:
        return lower[-1], f"nearest-lower (reported {v})"
    return avail[0], f"nearest-higher (reported {v})"


# --------------------------------------------------------------------------
class Harness:
    """One harness subprocess speaking the JSON-lines protocol."""

    def __init__(self, spec, hdir, log_path):
        self.spec, self.hdir, self.log_path = spec, hdir, log_path
        self.proc = None
        self.q = None
        self.restarts = 0

    def _expand(self, x):
        return x.replace("{dir}", self.hdir).replace("{root}", ROOT)

    def start(self):
        cmd = [self._expand(c) for c in self.spec["cmd"]]
        env = dict(os.environ)
        env.update({k: self._expand(v) for k, v in self.spec.get("env", {}).items()})
        for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                  "RAYON_NUM_THREADS", "GOMAXPROCS", "UV_THREADPOOL_SIZE"):
            env.setdefault(k, "1")
        cpu = sorted(os.sched_getaffinity(0))[-1]

        def pre():
            os.nice(19)
            try:
                os.sched_setaffinity(0, {cpu})
            except OSError:
                pass
        self.log = open(self.log_path, "ab")
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=self.log, cwd=self._expand(self.spec.get("cwd", "{dir}")),
                                     env=env, preexec_fn=pre, bufsize=0)
        self.q = queue.Queue()
        t = threading.Thread(target=self._reader, args=(self.proc.stdout, self.q), daemon=True)
        t.start()

    @staticmethod
    def _reader(f, q):
        buf = b""
        while True:
            chunk = f.readline()
            if not chunk:
                q.put(None)
                return
            buf += chunk
            if buf.endswith(b"\n"):
                q.put(buf)
                buf = b""

    def stop(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.stdin.close()
            except Exception:
                pass
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()           # only the PID we started
                self.proc.wait()
        self.proc = None
        try:
            self.log.close()
        except Exception:
            pass

    def kill(self):
        """Hard-kill the harness process we started (exact PID only)."""
        if self.proc is not None:
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait()
            self.proc = None
        try:
            self.log.close()
        except Exception:
            pass

    def restart(self):
        self.stop()
        self.restarts += 1
        self.start()

    def request(self, obj, timeout):
        """-> (status, response) where status in ok|crash|timeout."""
        if self.proc is None or self.proc.poll() is not None:
            self.restart()
        try:
            self.proc.stdin.write((json.dumps(obj, ensure_ascii=True) + "\n").encode())
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError):
            return "crash", "write failed (process exited)"
        try:
            line = self.q.get(timeout=timeout)
        except queue.Empty:
            return "timeout", f"no answer in {timeout}s"
        if line is None:
            rc = self.proc.poll()
            return "crash", f"EOF (exit code {rc})"
        try:
            return "ok", json.loads(line)
        except ValueError:
            return "crash", f"invalid JSON: {line[:200]!r}"


# --------------------------------------------------------------------------
def classify(case, ans):
    """-> (category, detail dict)"""
    n = len(case.cps)
    if isinstance(ans, str):
        if ans.startswith("err:"):
            return "ERROR", {"msg": ans[4:][:300]}
        return "ERROR", {"msg": f"malformed answer {ans[:100]!r}"}
    if not isinstance(ans, list) or not all(isinstance(b, int) and not isinstance(b, bool) for b in ans):
        return "ERROR", {"msg": f"malformed answer {str(ans)[:100]}"}
    if any(b < 0 or b > n for b in ans) or any(a >= b for a, b in zip(ans, ans[1:])):
        return "ERROR", {"msg": f"malformed boundaries {ans[:50]} (len {n})"}
    exp = set(case.expected[1:-1])
    got = {b for b in ans if 0 < b < n}
    if exp == got:
        return "PASS", {}
    extra = sorted(got - exp)
    missing = sorted(exp - got)
    return "MISMATCH", {"got": ans, "extra": extra, "missing": missing,
                        "rule_tags": case.tags_at(extra + missing)}


def run_cases(h, kind, cases, batch, timeout, max_restarts):
    """-> list of (category, detail) aligned with cases.

    A failed batch (crash / timeout / bad shape) kills the harness process and
    is bisected, so k bad inputs in a batch of n cost ~k*log2(n) extra requests;
    each surviving singleton failure is recorded as CRASH or TIMEOUT."""
    out = [None] * len(cases)

    def solve(idx, tmo):
        if h.restarts >= max_restarts:
            for i in idx:
                out[i] = ("CRASH", {"msg": "restart cap reached"})
            return
        st, resp = h.request({"op": "seg", "kind": kind, "s": [cases[i].text for i in idx]}, tmo)
        if st == "ok":
            r = resp.get("r") if isinstance(resp, dict) else None
            if isinstance(r, list) and len(r) == len(idx):
                for i, a in zip(idx, r):
                    out[i] = classify(cases[i], a)
                return
            st, resp = "crash", f"bad response shape: {str(resp)[:200]}"
        h.kill()                    # never reuse a process that hung or misbehaved
        if len(idx) == 1:
            out[idx[0]] = ("TIMEOUT" if st == "timeout" else "CRASH", {"msg": resp})
            return
        mid = len(idx) // 2
        sub_tmo = max(min(timeout, 20), tmo / 2)
        solve(idx[:mid], sub_tmo)
        solve(idx[mid:], sub_tmo)

    for s0 in range(0, len(cases), batch):
        solve(list(range(s0, min(s0 + batch, len(cases)))), timeout)
    return out


# --------------------------------------------------------------------------
def run_impl(spec, hdir, args, avail):
    name = spec["name"]
    os.makedirs(LOGS, exist_ok=True)
    log_path = os.path.join(LOGS, f"{name}.stderr")
    open(log_path, "wb").close()
    h = Harness(spec, hdir, log_path)
    h.start()
    st, info = h.request({"op": "info"}, 60)
    if st != "ok" or not isinstance(info, dict):
        h.stop()
        summ = {"name": name, "status": f"info failed: {st} {str(info)[:200]}", "ts": time.time()}
        json.dump(summ, open(os.path.join(RESULTS, f"{name}.summary.json"), "w"), indent=1)
        print(f"[{name}] info failed: {info}")
        return
    native, match = resolve_native(info.get("unicode"), avail)
    ov = spec.get("unicode_override")
    if ov and not normalize_version(info.get("unicode")):
        # Registry-documented version for impls that declare none (see impls.json
        # "unicode_override_evidence"); only used when the harness reports nothing.
        native, match = resolve_native(ov, avail)
        match = f"registry override {ov} ({match})"
    latest = avail[-1]
    kinds = [k for k in info.get("kinds", []) if k in KINDS and k in args.kinds]
    if args.versions == "all":
        vers = avail
    else:
        want = set()
        for w in args.versions.split(","):
            want.add(native if w == "native" else latest if w == "latest" else w)
        vers = [v for v in avail if v in want]
    batch = max(1, min(MAX_BATCH, spec.get("batch", args.batch)))
    timeout = spec.get("timeout_s", args.timeout)
    summ = {"name": name, "impl": info.get("impl"), "unicode_reported": info.get("unicode"),
            "native": native, "version_match": match, "latest": latest, "kinds": kinds,
            "spec_version": spec.get("version"), "status": "ok", "ts": time.time(), "runs": {}}
    jpath = os.path.join(RESULTS, f"{name}.jsonl")
    print(f"[{name}] {info.get('impl')} unicode={info.get('unicode')} -> native {native} ({match}); kinds={kinds}")
    with open(jpath, "w") as jf:
        jf.write(json.dumps({"type": "info", **{k: summ[k] for k in
                 ("name", "impl", "unicode_reported", "native", "version_match", "latest", "kinds")}}) + "\n")
        for kind in kinds:
            for v in vers:
                cases = load(kind, v)
                t0 = time.time()
                res = run_cases(h, kind, cases, batch, timeout, args.max_restarts)
                counts = {c: 0 for c in ("PASS", "MISMATCH", "ERROR", "CRASH", "TIMEOUT")}
                rules = {}
                written = 0
                for case, (cat, det) in zip(cases, res):
                    counts[cat] += 1
                    for t in case.tags:
                        r = rules.setdefault(t, {"cases": 0, "pass": 0, "fail_pos": 0})
                        r["cases"] += 1
                        r["pass"] += cat == "PASS"
                    if cat == "MISMATCH":
                        for p in det["extra"] + det["missing"]:
                            t = case.rules[p] if case.rules else "?"
                            rules.setdefault(t, {"cases": 0, "pass": 0, "fail_pos": 0})["fail_pos"] += 1
                    if cat != "PASS" and written < args.cap:
                        written += 1
                        jf.write(json.dumps({"kind": kind, "version": v, "line": case.line,
                                             "cat": cat, "cps": " ".join(f"{c:04X}" for c in case.cps),
                                             "expected": case.expected, "tags": case.tags, **det}) + "\n")
                n = len(cases)
                key = f"{kind}@{v}"
                summ["runs"][key] = {"kind": kind, "version": v, "n": n, **counts,
                                     "pass_rate": counts["PASS"] / n if n else None,
                                     "written": written, "secs": round(time.time() - t0, 2),
                                     "rules": rules}
                tag = " *native*" if v == native else ""
                print(f"[{name}] {key}: {counts['PASS']}/{n} pass, "
                      f"{counts['MISMATCH']} mismatch, {counts['ERROR']} err, "
                      f"{counts['CRASH']} crash, {counts['TIMEOUT']} timeout{tag}")
    h.stop()
    summ["restarts"] = h.restarts
    json.dump(summ, open(os.path.join(RESULTS, f"{name}.summary.json"), "w"), indent=1)


# --------------------------------------------------------------------------
def pct(run):
    if not run or not run["n"]:
        return "-"
    p = 100.0 * run["PASS"] / run["n"]
    s = f"{p:.2f}%" if p < 100 else "100%"
    bad = run["n"] - run["PASS"]
    if bad:
        extra = []
        for c in ("ERROR", "CRASH", "TIMEOUT"):
            if run.get(c):
                extra.append(f"{run[c]} {c.lower()}")
        s += f" ({bad} fail" + (", " + ", ".join(extra) if extra else "") + ")"
    return s


def rule_sort(t):
    m = re.match(r"([A-Z]+)(\d+)([a-z]?)", t)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else (t, 0, "")


def write_summary(avail):
    sums = []
    for p in sorted(glob.glob(os.path.join(RESULTS, "*.summary.json"))):
        try:
            sums.append(json.load(open(p)))
        except ValueError:
            pass
    latest = avail[-1]
    L = ["# Segmentation conformance summary", "",
         f"Test data: Unicode {', '.join(avail)} (`data/SHA256SUMS`). "
         f"Latest = {latest}.", "",
         "**Native** = the test file matching the Unicode version the implementation reports; "
         "this is the conformance verdict. Failures against other versions are version skew, "
         "not bugs. **Currency** = pass rate against the latest version.", "",
         "Pass rate = cases whose interior boundary set equals the expected set "
         "(offsets in code points).", ""]
    ok = [s for s in sums if s.get("status") == "ok"]
    bad = [s for s in sums if s.get("status") != "ok"]

    L += ["## Native conformance", "",
          "| impl | reports | version used | " + " | ".join(KINDS) + " |",
          "|---|---|---|" + "---|" * len(KINDS)]
    for s in ok:
        cells = [pct(s["runs"].get(f"{k}@{s['native']}")) if k in s["kinds"] else "n/a" for k in KINDS]
        L.append(f"| {s['name']} | {s.get('impl')} / Unicode {s.get('unicode_reported')} | "
                 f"{s['native']} ({s['version_match']}) | " + " | ".join(cells) + " |")
    L += ["", f"## Currency (vs Unicode {latest})", "",
          "| impl | " + " | ".join(KINDS) + " |", "|---|" + "---|" * len(KINDS)]
    for s in ok:
        cells = [pct(s["runs"].get(f"{k}@{latest}")) if k in s["kinds"] else "n/a" for k in KINDS]
        L.append(f"| {s['name']} | " + " | ".join(cells) + " |")

    L += ["", "## Matrix: impl x kind x version", "",
          "`*` marks the native version.", "",
          "| impl | kind | " + " | ".join(avail) + " |", "|---|---|" + "---|" * len(avail)]
    for s in ok:
        for k in s["kinds"]:
            cells = []
            for v in avail:
                r = s["runs"].get(f"{k}@{v}")
                c = "-" if not r else (f"{100.0 * r['PASS'] / r['n']:.1f}" if r["n"] else "-")
                cells.append(c + ("*" if v == s["native"] else ""))
            L.append(f"| {s['name']} | {k} | " + " | ".join(cells) + " |")

    L += ["", "## Failures by rule family (native version)", "",
          "Per rule: cases exercising it (pass %) and the number of disagreeing positions "
          "whose expected status was decided by that rule. Only rules with failures shown.", ""]
    any_rule = False
    for s in ok:
        for k in s["kinds"]:
            r = s["runs"].get(f"{k}@{s['native']}")
            if not r or r["PASS"] == r["n"]:
                continue
            rows = [(t, d) for t, d in r["rules"].items() if d["fail_pos"] or d["pass"] < d["cases"]]
            if not rows:
                continue
            any_rule = True
            L += [f"### {s['name']} / {k} @ {s['native']}", "",
                  "| rule | meaning | cases | pass % | failing positions |", "|---|---|---|---|---|"]
            for t, d in sorted(rows, key=lambda x: (-x[1]["fail_pos"], rule_sort(x[0]))):
                pr = f"{100.0 * d['pass'] / d['cases']:.1f}" if d["cases"] else "-"
                L.append(f"| {t} | {LABELS.get(t, '')} | {d['cases']} | {pr} | {d['fail_pos']} |")
            L.append("")
    if not any_rule:
        L += ["(none)", ""]

    L += ["## Errors / crashes / timeouts", ""]
    rows = []
    for s in ok:
        for key, r in sorted(s["runs"].items()):
            if r["ERROR"] or r["CRASH"] or r["TIMEOUT"]:
                rows.append(f"| {s['name']} | {key} | {r['ERROR']} | {r['CRASH']} | {r['TIMEOUT']} |")
    for s in bad:
        rows.append(f"| {s['name']} | (startup) | {s['status']} | | |")
    if rows:
        L += ["| impl | run | error | crash | timeout |", "|---|---|---|---|---|"] + rows
    else:
        L.append("(none)")
    L += ["", "## Interpretation", "",
          "Non-100% native cells are classified (bug / known / by design / test-file tailoring / "
          "stale data) in `findings/CLASSIFICATION.md`; per-library notes and reproducers are in "
          "`findings/`. Note: LineBreakTest.txt up to 15.1.0 uses the UAX #14 Example 7 regex "
          "tailoring of LB25, so an implementation of the default LB25 pair table fails a few "
          "dozen of those lines without being wrong (`tools/lb25_split.py`).", ""]
    with open(os.path.join(RESULTS, "SUMMARY.md"), "w") as f:
        f.write("\n".join(L))


# --------------------------------------------------------------------------
def main():
    global RESULTS, LOGS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--impl", action="append", help="glob on impl name (repeatable)")
    ap.add_argument("--kinds", default=",".join(KINDS))
    ap.add_argument("--versions", default="all", help="all | comma list of native,latest,X.Y.Z")
    ap.add_argument("--batch", type=int, default=2000)
    ap.add_argument("--timeout", type=float, default=120.0, help="seconds per batch")
    ap.add_argument("--cap", type=int, default=300, help="max non-PASS lines per (kind,version)")
    ap.add_argument("--max-restarts", type=int, default=200)
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--registry", default=os.path.join(ROOT, "harness", "*", "impls.json"),
                    help="glob of impls.json files (driver/selftest/impls.json = fault-injection fixture)")
    ap.add_argument("--results", default=RESULTS, help="results directory")
    args = ap.parse_args()
    args.kinds = args.kinds.split(",")
    RESULTS = os.path.abspath(args.results)
    LOGS = os.path.join(RESULTS, "logs")
    os.makedirs(RESULTS, exist_ok=True)
    avail = versions()
    if not args.summary_only:
        for jp in sorted(glob.glob(args.registry)):
            hdir = os.path.dirname(os.path.abspath(jp))
            for spec in json.load(open(jp)).get("impls", []):
                if args.impl and not any(fnmatch.fnmatch(spec["name"], g) for g in args.impl):
                    continue
                if spec.get("disabled"):
                    continue
                try:
                    run_impl(spec, hdir, args, avail)
                except Exception as e:  # keep going with other impls
                    print(f"[{spec['name']}] driver error: {type(e).__name__}: {e}")
    write_summary(avail)
    print(f"wrote {os.path.join(RESULTS, 'SUMMARY.md')}")


if __name__ == "__main__":
    main()
