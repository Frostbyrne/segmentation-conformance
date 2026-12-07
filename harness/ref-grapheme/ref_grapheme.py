#!/usr/bin/env python3
"""Pure-Python reference extended-grapheme-cluster segmenter (UAX #29).

Self-test implementation for the driver; reads the property data for ONE
Unicode version from data/<version>/:
    GraphemeBreakProperty.txt   Grapheme_Cluster_Break
    emoji-data.txt              Extended_Pictographic
    DerivedCoreProperties.txt   Indic_Conjunct_Break (InCB; present from 15.1)

Usage: ref_grapheme.py --version 18.0.0     (JSON-lines harness protocol on stdio)
       ref_grapheme.py --version 18.0.0 --selftest
"""
import argparse
import bisect
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_ranges(path, field_idx, value_filter=None, value_idx=None):
    """Return sorted [(lo, hi, value)] from a UCD-style semicolon file."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = [p.strip() for p in line.split(";")]
            if value_filter is not None and parts[field_idx] != value_filter:
                continue
            val = parts[value_idx] if value_idx is not None else parts[field_idx]
            r = parts[0]
            lo, _, hi = r.partition("..")
            out.append((int(lo, 16), int(hi or lo, 16), val))
    out.sort()
    return out


class Lookup:
    def __init__(self, ranges, default):
        self.lo = [r[0] for r in ranges]
        self.r = ranges
        self.default = default

    def __call__(self, cp):
        i = bisect.bisect_right(self.lo, cp) - 1
        if i >= 0 and self.r[i][0] <= cp <= self.r[i][1]:
            return self.r[i][2]
        return self.default


class GraphemeSegmenter:
    def __init__(self, version):
        d = os.path.join(ROOT, "data", version)
        self.version = version
        self.new_gb9c = tuple(map(int, version.split("."))) >= (18, 0)
        self.gcb = Lookup(load_ranges(os.path.join(d, "GraphemeBreakProperty.txt"), 1), "Other")
        self.extpict = Lookup(load_ranges(os.path.join(d, "emoji-data.txt"), 1,
                                          "Extended_Pictographic"), None)
        self.incb = Lookup(load_ranges(os.path.join(d, "DerivedCoreProperties.txt"), 1,
                                       "InCB", value_idx=2), "None")

    def boundaries(self, cps):
        n = len(cps)
        if n == 0:
            return [0]
        gcb = [self.gcb(c) for c in cps]
        ep = [self.extpict(c) is not None for c in cps]
        incb = [self.incb(c) for c in cps]
        out = [0]
        ri_run = 0            # number of consecutive RI ending at i-1
        emoji_state = 0       # 1: seen ExtPict Extend*, 2: ... ZWJ (just before i)
        # GB9c state. <=17.0: Consonant [Extend|Linker]* Linker [Extend|Linker]* x Consonant
        #   (1: after Consonant [Extend|Linker]*, 2: same with >=1 Linker).
        # >=18.0: ConjunctLinker ConjunctExtender* x LinkingConsonant (no leading
        #   consonant required; 2: after Linker Extend*).
        new9c = self.new_gb9c
        # initialise states for position 0
        ri_run = 1 if gcb[0] == "Regional_Indicator" else 0
        emoji_state = 1 if ep[0] else 0
        conj = 1 if incb[0] == "Consonant" else 0
        if new9c:
            conj = 2 if incb[0] == "Linker" else 0
        for i in range(1, n):
            a, b = gcb[i - 1], gcb[i]
            brk = self._decide(a, b, ri_run, emoji_state, conj, ep[i], incb[i])
            if brk:
                out.append(i)
            # update states with cps[i]
            ri_run = ri_run + 1 if b == "Regional_Indicator" else 0
            if ep[i]:
                emoji_state = 1
            elif emoji_state == 1 and b == "Extend":
                emoji_state = 1
            elif emoji_state == 1 and b == "ZWJ":
                emoji_state = 2
            else:
                emoji_state = 0
            if new9c:
                conj = 2 if incb[i] == "Linker" else (conj if incb[i] == "Extend" else 0)
            elif incb[i] == "Consonant":
                conj = 1
            elif conj and incb[i] == "Linker":
                conj = 2
            elif conj and incb[i] == "Extend":
                pass
            else:
                conj = 0
        out.append(n)
        return out

    @staticmethod
    def _decide(a, b, ri_run, emoji_state, conj, b_ep, b_incb):
        if a == "CR" and b == "LF":                                   # GB3
            return False
        if a in ("Control", "CR", "LF"):                              # GB4
            return True
        if b in ("Control", "CR", "LF"):                              # GB5
            return True
        if a == "L" and b in ("L", "V", "LV", "LVT"):                 # GB6
            return False
        if a in ("LV", "V") and b in ("V", "T"):                      # GB7
            return False
        if a in ("LVT", "T") and b == "T":                            # GB8
            return False
        if b in ("Extend", "ZWJ"):                                    # GB9
            return False
        if b == "SpacingMark":                                        # GB9a
            return False
        if a == "Prepend":                                            # GB9b
            return False
        if conj == 2 and b_incb == "Consonant":                       # GB9c
            return False
        if emoji_state == 2 and b_ep:                                 # GB11
            return False
        if b == "Regional_Indicator" and ri_run % 2 == 1:             # GB12/13
            return False
        return True                                                   # GB999


def serve(seg, version):
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            op = req.get("op")
            if op == "info":
                resp = {"impl": f"ref-grapheme (pure Python UAX29 reference, data {version})",
                        "unicode": version, "kinds": ["grapheme"]}
            elif op == "seg":
                res = []
                for s in req.get("s", []):
                    if req.get("kind") != "grapheme":
                        res.append("err:unsupported kind")
                        continue
                    try:
                        res.append(seg.boundaries([ord(c) for c in s]))
                    except Exception as e:  # never crash
                        res.append(f"err:{type(e).__name__}: {e}")
                resp = {"r": res}
            else:
                resp = {"error": f"unknown op {op!r}"}
        except Exception as e:
            resp = {"error": f"{type(e).__name__}: {e}"}
        out.write(json.dumps(resp) + "\n")
        out.flush()


def selftest(seg, version):
    sys.path.insert(0, ROOT)
    from oracle.breaktest import load
    cases = load("grapheme", version)
    bad = [c for c in cases if seg.boundaries(c.cps) != c.expected]
    print(f"{version}: {len(cases) - len(bad)}/{len(cases)} pass")
    for c in bad[:10]:
        print("  line", c.line, [hex(x) for x in c.cps], "exp", c.expected,
              "got", seg.boundaries(c.cps), c.tags)
    return not bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="18.0.0")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    seg = GraphemeSegmenter(a.version)
    if a.selftest:
        sys.exit(0 if selftest(seg, a.version) else 1)
    serve(seg, a.version)
