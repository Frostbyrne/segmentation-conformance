#!/usr/bin/env python3
"""Python segmentation harness (JSON lines protocol, see driver/run.py).

    seg_py.py regex      # regex module: \\X (grapheme), (?w)\\b default Unicode word boundaries (word)
    seg_py.py grapheme   # 'grapheme' package (grapheme only)
    seg_py.py uniseg     # 'uniseg' package (grapheme/word/sentence/line)

Python str indices are already code points.
"""
import json
import sys
from importlib.metadata import version as pkg_version


def cum(lengths_iter, n):
    out = [0]
    p = 0
    for ln in lengths_iter:
        p += ln
        out.append(p)
    if out[-1] != n:
        raise ValueError(f"segments cover {out[-1]} of {n} code points")
    return out


def bounds_from_positions(pos, n):
    # pos: boundary positions (any subset); normalise to sorted incl. 0 and n
    s = set(pos)
    s.add(0)
    s.add(n)
    return sorted(s)


def make(cfg):
    if cfg == "regex":
        import regex
        gx = regex.compile(r"\X", regex.DOTALL)
        wb = regex.compile(r"(?w)\b")

        def g(s):
            if not s:
                return [0]
            return cum((len(m) for m in gx.findall(s)), len(s))

        def w(s):
            if not s:
                return [0]
            return bounds_from_positions((m.start() for m in wb.finditer(s)), len(s))

        info = {"impl": f"regex (PyPI) {pkg_version('regex')} (module __version__ {regex.__version__})",
                "unicode": "18.0.0",
                "unicode_note": "regex exposes no version constant; 18.0.0 determined empirically "
                                "(matches \\p{Alphabetic} for code points first Alphabetic in 18.0.0)",
                "kinds": ["grapheme", "word"],
                "note": "word = positions where (?w)\\b (WORD flag: default Unicode word boundary) matches, plus 0 and len"}
        return info, {"grapheme": g, "word": w}

    if cfg == "grapheme":
        import grapheme

        def g(s):
            if not s:
                return [0]
            return cum(grapheme.grapheme_lengths(s), len(s))

        info = {"impl": f"grapheme (PyPI) {pkg_version('grapheme')}",
                "unicode": grapheme.UNICODE_VERSION, "kinds": ["grapheme"]}
        return info, {"grapheme": g}

    if cfg == "uniseg":
        import uniseg
        from uniseg.graphemecluster import grapheme_cluster_boundaries
        from uniseg.wordbreak import word_boundaries
        from uniseg.sentencebreak import sentence_boundaries
        from uniseg.linebreak import line_break_boundaries

        def wrap(f):
            def h(s):
                if not s:
                    return [0]
                return bounds_from_positions(list(f(s)), len(s))
            return h

        info = {"impl": f"uniseg (PyPI) {pkg_version('uniseg')}",
                "unicode": uniseg.unidata_version,
                "unicode_note": f"package tables {uniseg.unidata_version}; general category / EAW via "
                                f"stdlib unicodedata {__import__('unicodedata').unidata_version}",
                "kinds": ["grapheme", "word", "sentence", "line"]}
        return info, {"grapheme": wrap(grapheme_cluster_boundaries), "word": wrap(word_boundaries),
                      "sentence": wrap(sentence_boundaries), "line": wrap(line_break_boundaries)}
    raise SystemExit(f"unknown config {cfg!r}")


def main():
    cfg = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        info, fns = make(cfg)
    except Exception as e:  # report but keep serving
        info, fns = {"impl": f"python:{cfg} (load failed: {e})", "unicode": None, "kinds": []}, {}
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            op = req.get("op")
            if op == "info":
                resp = info
            elif op == "seg":
                f = fns.get(req.get("kind"))
                r = []
                for s in req.get("s", []):
                    if f is None:
                        r.append(f"err:kind {req.get('kind')} unsupported")
                        continue
                    try:
                        r.append(f(s))
                    except Exception as e:  # noqa: BLE001
                        r.append(f"err:{type(e).__name__}: {e}"[:300])
                resp = {"r": r}
            else:
                resp = {"error": f"unknown op {op!r}"}
        except Exception as e:  # noqa: BLE001
            resp = {"error": f"bad request: {e}"[:300]}
        out.write(json.dumps(resp, ensure_ascii=True) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
