# segmentation-conformance

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25011730.svg)](https://doi.org/10.5281/zenodo.25011730)

Cross-implementation conformance lab for Unicode text segmentation
(UAX #29 grapheme/word/sentence, UAX #14 line) against the official
`*BreakTest.txt` files, Unicode 13.0.0 to 18.0.0.

29 library configurations (C, Rust, Go, Python, JavaScript/Node/Bun, Java, .NET, PHP)
plus a pure-Python reference grapheme segmenter, run through one JSON-lines driver.
Each implementation is judged against the test file for the Unicode version it
**claims** (native); the pass rate against 18.0.0 is reported separately as
**currency** (version lag is never counted as a bug).

## Results (2026-12-07)

- 0 errors, crashes or timeouts across 36 configs x all kinds x 7 versions.
- 100% native conformance: icu4c 78.3, icu4j 79.1, Node and Bun Intl.Segmenter,
  @formatjs/intl-segmenter, PHP intl, libgrapheme, utf8proc, graphemer, go uniseg
  (`First*`), unicode-segmentation, ICU4X (stable g/w/s and `neo`), finl_unicode,
  Python regex / grapheme / uniseg, linebreak (npm).
- **New bug:** Rust `unicode-linebreak` 0.1.5 ignores the East Asian width condition
  of LB30 and the unassigned-pictographic clause of LB30b (its own test skips those lines).
  `findings/unicode-linebreak.md`, `findings/repro/unicode-linebreak/`.
- Known: .NET 10 `StringInfo` lacks GB9c (dotnet/runtime#111546); ICU4X
  `new_17_for_non_complex_scripts` doesn't apply LB1 to SA marks; uniseg `Step` can't
  break inside grapheme clusters.
- Unicode 18.0 rewrote GB9c; every 17.0 implementation fails exactly those 10 grapheme cases
  at 18.0.
- LineBreakTest.txt up to 15.1.0 uses the UAX #14 Example 7 tailoring of LB25, so an
  implementation of the default LB25 fails ~34 lines legitimately (`tools/lb25_split.py`).

Classification of every non-100% cell: `findings/CLASSIFICATION.md`.
Matrices: `results/SUMMARY.md`. Grapheme rule families: `findings/RULE_FAMILIES.md`.

## Usage

    data/fetch.sh                          # download + sha256-verify test/property files (data/SHA256SUMS)
    python3 -I oracle/breaktest.py         # parse all test files, list rule families per version
    harness/<dir>/build.sh                 # build/pin one harness family (impls.json registers configs)
    python3 -I driver/run.py               # run all impls -> results/*.jsonl, *.summary.json, SUMMARY.md
    python3 -I driver/run.py --impl 'icu*' --kinds grapheme,line --versions native,latest
    python3 -I driver/run.py --summary-only
    python3 -I driver/run.py --registry driver/selftest/impls.json --results /tmp/x   # fault-injection self-test
    python3 -I tools/lb25_split.py <impl> <version>      # split line failures: LB25 tailoring vs other
    python3 -I tools/version_probe.py -- <harness cmd>   # infer Unicode data version from new letters
    python3 -I tools/rule_families.py > findings/RULE_FAMILIES.md

Harness families: `harness/c-js` (ICU4C, libgrapheme, utf8proc, Intl.Segmenter on
Node/Bun, graphemer, grapheme-splitter, formatjs, linebreak), `harness/rust-go-py`
(unicode-segmentation, unicode-linebreak, finl_unicode, ICU4X, uniseg, regex, grapheme,
uniseg-py), `harness/jvm-dotnet-php` (java.text on JDK 21/26, ICU4J, .NET StringInfo,
PHP intl), `harness/ref-grapheme` (reference).

Large downloads (Temurin JDK, Bun binary, Rust/Go caches) are deleted after runs to
save disk; re-run the family's `build.sh` (needs network; sha256-pinned) before
running those configs again.

Harness protocol: see driver/run.py docstring (JSON lines; boundaries in code points incl. 0 and len).
A registry entry may set `"unicode_override"` (with `"unicode_override_evidence"`) for
implementations that declare no Unicode version; it is used only when the harness reports none.
