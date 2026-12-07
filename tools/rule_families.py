#!/usr/bin/env python3
"""Cross-impl grapheme rule-family table (failing cases / failing positions)
at each impl's native version and at the latest version, from results/*.summary.json.

    python3 -I tools/rule_families.py > findings/RULE_FAMILIES.md
"""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAMS = [("GB9c", ["GB9c"]), ("GB11", ["GB11"]), ("GB12/13", ["GB12", "GB13"]),
        ("GB9/9a/9b", ["GB9", "GB9a", "GB9b"]), ("other GB", None)]
out = ["# Grapheme failures by rule family", "",
       "Cell = failing positions blamed on the family (cases exercising it that fail).",
       "`native` = impl's own Unicode version; `latest` = 18.0.0 (version skew, not bugs).", "",
       "| impl | native | " + " | ".join(f"{f} native" for f, _ in FAMS) + " | " +
       " | ".join(f"{f} @18.0" for f, _ in FAMS[:3]) + " |",
       "|---|---|" + "---|" * (len(FAMS) + 3)]
named = {t for _, ts in FAMS if ts for t in ts}
for p in sorted(glob.glob(f"{ROOT}/results/*.summary.json")):
    s = json.load(open(p))
    if s.get("status") != "ok" or "grapheme" not in s["kinds"] or s["name"].startswith("ref-grapheme-"):
        continue
    def cell(ver, ts):
        r = s["runs"].get(f"grapheme@{ver}")
        if not r:
            return "-"
        rows = [(t, d) for t, d in r["rules"].items() if (t in ts if ts else t not in named)]
        fp = sum(d["fail_pos"] for _, d in rows)
        fc = sum(d["cases"] - d["pass"] for _, d in rows)
        return "0" if not fp and not fc else f"{fp} ({fc})"
    out.append(f"| {s['name']} | {s['native']} | " + " | ".join(cell(s["native"], ts) for _, ts in FAMS)
               + " | " + " | ".join(cell(s["latest"], ts) for _, ts in FAMS[:3]) + " |")
print("\n".join(out))
