# ICU4X icu_segmenter 2.4.0 — no new bugs; two documented deviations

Configs: `rust-icu4x` (stable grapheme/word/sentence, 17.0: 100%), `rust-icu4x-neo`
(`unstable` `new_neo*`, 18.0: 100% on all four kinds), and three line configs.

1. **Stable `LineSegmenter` (`new_auto`, `new_for_non_complex_scripts`) — 15.1 rules.**
   34/10274 failures vs LineBreakTest-15.1.0, all 34 are LB25-tailoring artifacts
   (`tools/lb25_split.py`: 34 artifacts, 0 other). LineBreakTest ≤15.1 uses the
   UAX #14 Example 7 regex tailoring of LB25; ICU4X implements the default pair
   table and tests against its own edited copy headed
   "THIS IS NOT LineBreakTest-15.1.0.txt" (components/segmenter/tests/testdata,
   see also closed #7828). Not a bug. Default strictness is Strict, not Normal
   (documented). Classified: by design / test-file tailoring.
2. **`unstable` `LineSegmenter::new_17_for_non_complex_scripts`** — 10/19338 at 17.0,
   all SA-class (Thai/Myanmar) marks: e.g. `0E31 102C` expected `[0,2]`, got `[0,1,2]`
   (LB1 maps SA Mn/Mc to CM, then LB9). **KNOWN**: the crate's spec test calls this
   constructor with `allow_lb1_violation = true` and has
   "TODO: The current line breaking implementation does not fully apply LB1"
   (components/segmenter/tests/spec_test.rs @ bee8fe84, line 87); issue #8381
   (open feedback request for the Unicode 17 segmenters) states the PRI 555 `neo`
   engine "fixes some bugs ... especially boundaries around complex scripts".
   Second library at 17.0: ICU4C 78.3 passes these lines; `new_neo_*` (18.0) passes too.
   https://github.com/unicode-org/icu4x/issues/8381
