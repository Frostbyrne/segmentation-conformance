#!/usr/bin/env python3
"""Quick protocol/sanity check of every config in impls.json against the
test file of its reported Unicode version (nearest lower available).
Not the official driver; prints pass counts only.

    python3 -I harness/rust-go-py/selfcheck.py [name-glob]
"""
import fnmatch
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from oracle.breaktest import load, versions  # noqa: E402


def vkey(v):
    return tuple(int(x) for x in v.split("."))


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else "*"
    reg = json.load(open(os.path.join(HERE, "impls.json")))
    avail = versions()
    for spec in reg["impls"]:
        if not fnmatch.fnmatch(spec["name"], pat):
            continue
        cmd = [c.replace("{dir}", HERE).replace("{root}", ROOT) for c in spec["cmd"]]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                             encoding="utf-8", env={**os.environ, **spec.get("env", {})})

        def ask(o):
            p.stdin.write(json.dumps(o, ensure_ascii=True) + "\n")
            p.stdin.flush()
            return json.loads(p.stdout.readline())
        info = ask({"op": "info"})
        uv = info.get("unicode") or avail[-1]
        lower = [a for a in avail if vkey(a) <= vkey(uv)] or avail[:1]
        v = lower[-1]
        parts = []
        for kind in info.get("kinds", []):
            cases = load(kind, v)
            ok = err = 0
            for i in range(0, len(cases), 2000):
                chunk = cases[i:i + 2000]
                r = ask({"op": "seg", "kind": kind,
                         "s": ["".join(map(chr, c.cps)) for c in chunk]})["r"]
                for c, got in zip(chunk, r):
                    if isinstance(got, str):
                        err += 1
                    elif got == c.expected:
                        ok += 1
            parts.append(f"{kind} {ok}/{len(cases)}" + (f" err={err}" if err else ""))
        p.stdin.close()
        p.wait(timeout=30)
        print(f"{spec['name']:28s} u={uv:8s} vs {v}: " + "; ".join(parts), flush=True)


if __name__ == "__main__":
    main()
