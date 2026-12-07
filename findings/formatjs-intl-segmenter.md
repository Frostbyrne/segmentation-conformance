# @formatjs/intl-segmenter 12.3.5 — no declared Unicode version

The package declares no Unicode/CLDR version, so the driver originally judged it
against 18.0 (10 GB9c failures = version skew). `tools/version_probe.py` (a
character-data probe that does not use the break tests) shows 60/60 letters new
in 14.0–17.0 are treated as ALetter and 0/60 letters new in 18.0 are, the same
signature as ICU4C 78.3 and Node Intl (Unicode 17.0); ICU4X neo (18.0) gives 60/60
for 18.0. `harness/c-js/impls.json` therefore sets `"unicode_override": "17.0.0"`
(driver applies it only when the harness reports no version; match type
"registry override"). At 17.0: grapheme, word, sentence 100%.
