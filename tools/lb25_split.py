#!/usr/bin/env python3
"""Split native line-break failures into LB25-tailoring artifacts vs other.

LineBreakTest.txt up to 15.1.0 uses the regex tailoring of numbers from
UAX #14 Example 7 (section 8.2) instead of the default LB25 pair table.  An
implementation of the *default* LB25 legitimately keeps pairs like CL x PO
together where the test file breaks.  A failing position is called an
LB25-tailoring artifact if the expected status is a break, the impl did not
break, and (effective left class, right class) is one of the default LB25
pairs.  Classes come from the test file's own comment column.

    python3 -I tools/lb25_split.py rust-unicode-linebreak 15.0.0
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = {("CL","PO"),("CP","PO"),("CL","PR"),("CP","PR"),("NU","PO"),("NU","PR"),("PO","OP"),
         ("PO","NU"),("PR","OP"),("PR","NU"),("HY","NU"),("IS","NU"),("NU","NU"),("SY","NU")}

def classes(path, lineno):
    line = open(path, encoding="utf-8").read().split("\n")[lineno - 1]
    toks = re.findall(r"\(([A-Za-z0-9_]+)[^()]*\)", line.split("#", 1)[1])
    # comment classes look like "SA_AL", "CP_CP30", "CM1_CM": take the resolved
    # (last) component and drop the trailing sub-rule digits
    return [re.sub(r"\d+$", "", t.split("_")[-1]) for t in toks]

def main(impl, ver):
    tf = f"{ROOT}/data/{ver}/LineBreakTest.txt"
    art, other = [], []
    for l in open(f"{ROOT}/results/{impl}.jsonl"):
        d = json.loads(l)
        if d.get("kind") != "line" or d.get("version") != ver:
            continue
        cl = classes(tf, d["line"])
        is_art = bool(d["missing"]) and not d["extra"]
        for p in d["missing"]:
            j = p - 1
            while j > 0 and cl[j] in ("CM", "ZWJ") and cl[j - 1] not in ("BK", "CR", "LF", "NL", "SP", "ZW"):
                j -= 1
            left = "AL" if cl[j] in ("CM", "ZWJ") else cl[j]   # LB10
            if (left, cl[p]) not in PAIRS:
                is_art = False
        (art if is_art else other).append((d["line"], d["cps"], d["expected"], d["got"], cl))
    print(f"{impl} line@{ver}: {len(art)} LB25-tailoring artifacts, {len(other)} other")
    for o in other:
        print("  other:", *o)

if __name__ == "__main__":
    main(*sys.argv[1:3])
