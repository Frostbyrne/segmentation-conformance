#!/usr/bin/env python3
"""Fault-injection harness for the driver self-test.  Wraps the reference
grapheme segmenter (Unicode 15.1 data, reports "15.1") but misbehaves:
  text == <U+1F1E6 U+0308 U+0020>       -> process exits (CRASH)
  text == <U+0915 U+094D x> (3 cps)     -> hangs (TIMEOUT)
  text starts with U+0600               -> "err:refused" (ERROR)
  text starts with U+000D               -> unsorted boundaries (ERROR, malformed)
  text contains U+200D (and >1 cluster) -> drops first interior boundary (MISMATCH)
  kind "word"                           -> "err:" for everything
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "harness", "ref-grapheme"))
from ref_grapheme import GraphemeSegmenter  # noqa: E402

RI_A, DIAER, KA, VIRAMA, ARABIC_NUM, ZWJ = "\U0001F1E6", "̈", "क", "्", "؀", "‍"
seg = GraphemeSegmenter("15.1.0")
for line in sys.stdin:
    req = json.loads(line)
    if req["op"] == "info":
        print(json.dumps({"impl": "faulty-fixture 0", "unicode": "15.1", "kinds": ["grapheme", "word"]}), flush=True)
        continue
    r = []
    for s in req["s"]:
        if req["kind"] == "word":
            r.append("err:word unsupported here")
            continue
        if s == RI_A + DIAER + " ":
            os._exit(3)
        if s.startswith(KA + VIRAMA) and len(s) == 3:
            time.sleep(3600)
        if s.startswith(ARABIC_NUM):
            r.append("err:refused")
            continue
        b = seg.boundaries([ord(c) for c in s])
        if s.startswith("\r"):
            b = b[::-1]
        elif ZWJ in s and len(b) > 2:
            b = b[:1] + b[2:]
        r.append(b)
    print(json.dumps({"r": r}), flush=True)
