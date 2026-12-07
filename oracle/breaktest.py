"""Parser for the Unicode break conformance test files (UAX #29 / UAX #14).

Each data line looks like

    ÷ 0061 × 0308 ÷ 0062 ÷\t#  ÷ [1.0] LATIN SMALL ... (Other) × [9.0] ... ÷ [2.0]

The left part gives the expected break opportunities ("÷" break, "×" no break)
between hex code points; the comment column repeats them with the number of the
rule (as numbered in the corresponding *BreakTest.html) that decided each
position.  We turn every line into a Case with

    cps        list of code points
    text       the Python str
    expected   sorted boundary offsets in code points, always including 0 and len
    rules      per-position rule IDs (len(cps)+1 entries, e.g. 'GB9c', 'LB21a',
               'sot' / 'eot' for the two ends); None if the comment is unparsable
    tags       sorted set of interior rule IDs exercised (the rule families)

Rule-number -> rule-ID mapping (see rule_id()):
    N.0            -> <P>N                (GB11, WB4, LB28 ...)
    N.d  (1 digit) -> <P>N + letter(d)    (GB9.3 -> GB9c, WB3.3 -> WB3c, LB21.1 -> LB21a)
    N.0x           -> <P>N                (sub-rules of one rule: LB25.03, LB7.01)
    N.kx (k>=1)    -> <P>N + letter(k)    (LB15.11 -> LB15a, LB30.21 -> LB30b, LB28.11 -> LB28a)
    999 / 998      -> <P>999 / SB998
plus overrides for oddities: LB 12.2/12.3 in <=15.0 were variants of LB12a;
LB 25.xx (01..15 in 16.0+) are all sub-rules of LB25; LB 999.0 is LB31.  The mapping was checked against the rule tables in each
version's *BreakTest.html.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

KINDS = ("grapheme", "word", "sentence", "line")
FILES = {"grapheme": "GraphemeBreakTest.txt", "word": "WordBreakTest.txt",
         "sentence": "SentenceBreakTest.txt", "line": "LineBreakTest.txt"}
PREFIX = {"grapheme": "GB", "word": "WB", "sentence": "SB", "line": "LB"}
OVERRIDES = {("line", "12.2"): "LB12a", ("line", "12.3"): "LB12a"}

# Human-readable labels for rule families (used in summaries).
LABELS = {
    "GB3": "CR x LF", "GB4": "break after controls", "GB5": "break before controls",
    "GB6": "Hangul L", "GB7": "Hangul LV/V", "GB8": "Hangul LVT/T",
    "GB9": "x Extend/ZWJ", "GB9a": "x SpacingMark", "GB9b": "Prepend x",
    "GB9c": "Indic conjunct (InCB)", "GB11": "emoji ZWJ sequence",
    "GB12": "regional indicators (sot)", "GB13": "regional indicators",
    "GB999": "otherwise break",
    "WB3": "CR x LF", "WB3a": "break after newlines", "WB3b": "break before newlines",
    "WB3c": "ZWJ x ExtPict", "WB3d": "WSegSpace x WSegSpace", "WB4": "ignore Extend/Format/ZWJ",
    "WB5": "letter x letter", "WB6": "letter x Mid letter", "WB7": "letter Mid x letter",
    "WB7a": "Hebrew x '", "WB7b": "Hebrew x \" Hebrew", "WB7c": "Hebrew \" x Hebrew",
    "WB8": "digit x digit", "WB9": "letter x digit", "WB10": "digit x letter",
    "WB11": "digit Mid x digit", "WB12": "digit x Mid digit", "WB13": "Katakana",
    "WB13a": "x ExtendNumLet", "WB13b": "ExtendNumLet x", "WB15": "regional indicators (sot)",
    "WB16": "regional indicators", "WB999": "otherwise break",
    "SB3": "CR x LF", "SB4": "break after ParaSep", "SB5": "ignore Extend/Format",
    "SB6": "ATerm x Numeric", "SB7": "Upper ATerm x Upper", "SB8": "ATerm ... x Lower",
    "SB8a": "SATerm x SContinue", "SB9": "SATerm x Close/Sp", "SB10": "SATerm x Sp",
    "SB11": "break after sentence end", "SB998": "otherwise no break",
    "LB4": "BK !", "LB5": "CR/LF/NL", "LB6": "x hard break", "LB7": "x SP/ZW",
    "LB8": "ZW SP* /", "LB8a": "ZWJ x", "LB9": "combining marks", "LB10": "lone CM as AL",
    "LB11": "WJ", "LB12": "GL x", "LB12a": "x GL", "LB13": "x EX/CL/CP/SY",
    "LB14": "OP SP* x", "LB15": "QU SP* x OP (old)", "LB15a": "initial quote Pi",
    "LB15b": "final quote Pf", "LB15c": "SP / IS NU", "LB15d": "x IS", "LB16": "CL/CP SP* x NS",
    "LB17": "B2 SP* x B2", "LB18": "SP /", "LB19": "quotes", "LB19a": "East Asian quotes",
    "LB20": "CB", "LB20a": "word-initial hyphen", "LB21": "x BA/HY/NS, BB x",
    "LB21a": "Hebrew + hyphen", "LB21b": "SY x HL", "LB22": "x IN", "LB23": "letters/digits",
    "LB23a": "PR/PO with ideographs", "LB24": "PR/PO with letters", "LB25": "numbers",
    "LB26": "Korean syllable blocks", "LB27": "Korean + PR/PO", "LB28": "AL x AL",
    "LB28a": "Brahmic orthographic syllables (AK/AP/AS)", "LB29": "IS x AL",
    "LB30": "AL/NU x OP, CP x AL", "LB30a": "regional indicators",
    "LB30b": "emoji modifier", "LB31": "otherwise break",
}

_HEX = re.compile(r"^[0-9A-Fa-f]{4,6}$")
_RULE = re.compile(r"([÷×])\s*\[(\d+)\.(\d+)\]")


@dataclass
class Case:
    kind: str
    version: str
    line: int
    cps: list
    expected: list
    rules: list | None
    tags: list = field(default_factory=list)

    @property
    def text(self) -> str:
        return "".join(map(chr, self.cps))

    def tags_at(self, positions):
        if not self.rules:
            return []
        return sorted({self.rules[p] for p in positions if 0 <= p < len(self.rules)})


def rule_id(kind: str, major: str, frac: str, has_two_digit: set) -> str:
    p = PREFIX[kind]
    o = OVERRIDES.get((kind, f"{major}.{frac}"))
    if o:
        return o
    n = int(major)
    if kind == "line" and n == 25:      # LB25 sub-rules run 25.01..25.15 (no LB25a exists)
        return "LB25"
    if kind == "line" and n == 999:     # "÷ Any" is LB31 in UAX #14 numbering
        return "LB31"
    if n >= 998:
        return f"{p}{n}"
    if set(frac) == {"0"}:
        return f"{p}{n}"
    if len(frac) == 1:
        return f"{p}{n}{chr(ord('a') + int(frac) - 1)}"
    if frac[0] == "0":
        return f"{p}{n}"
    return f"{p}{n}{chr(ord('a') + int(frac[0]) - 1)}"


def _parse_line(raw: str):
    data, _, comment = raw.partition("#")
    toks = data.split()
    if not toks:
        return None
    cps, marks = [], []
    for t in toks:
        if t in ("÷", "×"):
            marks.append(t)
        elif _HEX.match(t):
            cps.append(int(t, 16))
        else:
            raise ValueError(f"bad token {t!r}")
    if len(marks) != len(cps) + 1:
        raise ValueError("marks/code points mismatch")
    nums = _RULE.findall(comment)
    if len(nums) != len(marks) or any(a != b for a, (b, _, _) in zip(marks, nums)):
        nums = None
    return cps, marks, nums


def load(kind: str, version: str, data_dir: str = DATA) -> list:
    path = os.path.join(data_dir, version, FILES[kind])
    parsed = []
    with open(path, encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            raw = raw.rstrip("\n")
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            r = _parse_line(raw)
            if r:
                parsed.append((i, *r))
    # which majors have two-digit sub-numbers starting with 0 (N.0x) in this file
    two = {int(a) for _, _, _, nums in parsed if nums for _, a, b in nums
           if len(b) == 2 and b[0] == "0" and b != "00"}
    cases = []
    for i, cps, marks, nums in parsed:
        n = len(cps)
        expected = sorted({0, n} | {k for k, m in enumerate(marks) if m == "÷"})
        rules = None
        if nums:
            rules = []
            for k, (_, a, b) in enumerate(nums):
                if k == 0:
                    rules.append("sot")
                elif k == n:
                    rules.append("eot")
                else:
                    rules.append(rule_id(kind, a, b, two))
        tags = sorted(set(rules[1:-1])) if rules else []
        cases.append(Case(kind, version, i, cps, expected, rules, tags))
    return cases


def versions(data_dir: str = DATA) -> list:
    vs = [d for d in os.listdir(data_dir)
          if re.match(r"^\d+\.\d+\.\d+$", d) and os.path.isdir(os.path.join(data_dir, d))]
    return sorted(vs, key=lambda v: tuple(map(int, v.split("."))))


if __name__ == "__main__":
    import collections
    import sys
    vs = sys.argv[1:] or versions()
    for v in vs:
        for k in KINDS:
            cs = load(k, v)
            bad = sum(c.rules is None for c in cs)
            cnt = collections.Counter(t for c in cs for t in c.tags)
            print(f"{v} {k:8s} cases={len(cs):6d} unparsed-comments={bad} "
                  f"rules={len(cnt)}: " + " ".join(sorted(cnt, key=lambda t: (re.sub(r'\D', '', t).zfill(4), t))))
