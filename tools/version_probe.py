#!/usr/bin/env python3
"""Character-data version probe (independent of the break tests).

For each Unicode version V, take code points that are Alphabetic in V but
were unassigned in the previous version (from DerivedCoreProperties.txt and
emoji-free scripts), excluding ideographic/kana/SA ranges, and ask a harness
to word-segment "a<cp>a".  If the harness knows the letter, the three code
points form one word (boundaries [0,3]); otherwise it breaks around it.

    python3 -I tools/version_probe.py -- node harness/c-js/js/seg.mjs formatjs
"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERS = ["13.0.0", "14.0.0", "15.0.0", "15.1.0", "16.0.0", "17.0.0", "18.0.0"]

def parse(path, prop):
    s = set()
    for line in open(path, encoding="utf-8"):
        line = line.split("#")[0].strip()
        if not line:
            continue
        f = [x.strip() for x in line.split(";")]
        if f[1] != prop:
            continue
        a, _, b = f[0].partition("..")
        s.update(range(int(a, 16), int(b or a, 16) + 1))
    return s

def gcb_all(path):
    s = set()
    for line in open(path, encoding="utf-8"):
        line = line.split("#")[0].strip()
        if line:
            a, _, b = line.split(";")[0].strip().partition("..")
            s.update(range(int(a, 16), int(b or a, 16) + 1))
    return s

def main():
    cmd = sys.argv[sys.argv.index("--") + 1:]
    alpha = {v: parse(f"{ROOT}/data/{v}/DerivedCoreProperties.txt", "Alphabetic") for v in VERS}
    ext = {v: gcb_all(f"{ROOT}/data/{v}/GraphemeBreakProperty.txt") for v in VERS}
    excl = lambda c: (0x2E80 <= c <= 0x9FFF or 0x20000 <= c <= 0x3FFFF or 0x3040 <= c <= 0x30FF
                      or 0x0E00 <= c <= 0x0EFF or 0x1000 <= c <= 0x109F or 0x1780 <= c <= 0x17FF
                      or 0xA9E0 <= c <= 0xAAFF or 0x11700 <= c <= 0x1174F or 0x18B00 <= c <= 0x18D8F
                      or 0x17000 <= c <= 0x187FF or 0x1B000 <= c <= 0x1B2FF)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    def ask(o):
        p.stdin.write(json.dumps(o) + "\n"); p.stdin.flush()
        return json.loads(p.stdout.readline())
    print("info:", ask({"op": "info"}))
    prev_alpha = set()
    for i, v in enumerate(VERS):
        if i == 0:
            prev_alpha = alpha[v]; continue
        new = sorted(c for c in alpha[v] - alpha[VERS[i - 1]]
                     if not excl(c) and c not in ext[v])[:60]
        if not new:
            print(v, "no probe letters"); continue
        r = ask({"op": "seg", "kind": "word", "s": ["a" + chr(c) + "a" for c in new]})
        res = r.get("r") or []
        joined = sum(1 for b in res if b == [0, 3])
        print(f"{v}: {joined}/{len(new)} new letters treated as ALetter")
    p.stdin.close(); p.wait()

main()
