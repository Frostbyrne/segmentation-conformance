# Classification of non-conformance (run of 2026-12-07)

Test data: Unicode 13.0.0–18.0.0 `*BreakTest.txt` (sha256-pinned, `data/SHA256SUMS`).
36 registered configs (29 library configs + 7 ref-grapheme versions), all four kinds where
supported, every version: 0 ERROR, 0 CRASH, 0 TIMEOUT, 0 startup failures.
Full numbers: `results/SUMMARY.md`; grapheme rule families: `findings/RULE_FAMILIES.md`.

A failure counts as a **candidate bug** only against the test file of the Unicode
version the library itself claims (native). Failures against newer files are version lag.

## Every native cell below 100%

| impl | kind @ native | pass | failing rules | class | finding |
|---|---|---|---|---|---|
| rust-unicode-linebreak 0.1.5 | line @15.0 | 7595/7654 | LB31 58, LB30b 1 | **25 = NEW bug** (LB30 EA exclusion 24, LB30b Cn clause 1); 34 = LB25 test-file tailoring | `unicode-linebreak.md` |
| dotnet-stringinfo / -textelementenumerator (.NET 10.0.9) | grapheme @16.0 | 1086/1093 | GB9c 8 pos | **KNOWN bug** dotnet/runtime#111546 | `dotnet.md` |
| rust-icu4x-line17 (`unstable` `new_17_for_non_complex_scripts`) | line @17.0 | 19328/19338 | LB9 9, LB28 1 | **KNOWN** (LB1 TODO in spec_test.rs; #8381) | `icu4x.md` |
| rust-icu4x-line, -line-noncomplex (stable, 15.1 rules) | line @15.1 | 10240/10274 | LB31 34 | by design: all 34 are LB25 test-file tailoring | `icu4x.md` |
| go-uniseg-step (`StepString`) | line @15.0 | 7339/7654 | LB18 254, LB31 60, ... | **KNOWN / by design**: Step cannot break inside a grapheme cluster | `uniseg-go.md` |
| go-uniseg-step | word @15.0 | 1822/1823 | WB999 1 | **KNOWN** (case skipped in uniseg's step_test.go) | `uniseg-go.md` |
| java-text-jdk21 | word/sentence/line @15.0 | 79.1% / 77.9% / 62.9% | many | not claimed (JDK only claims UAX #29 for graphemes) | `java-text.md` |
| java-text-jdk26 | word/sentence/line @17.0 | 77.8% / 77.3% / 62.3% | many | not claimed | `java-text.md` |
| grapheme-splitter 1.0.4 | grapheme @13.0 (claims 10.0) | 597/602 | GB11 4, GB9 2 | stale data (no 10.0 test file) | `grapheme-splitter.md` |

All other native cells are 100%: icu4c, icu4j, node/bun Intl.Segmenter, formatjs
(17.0 via documented override), php-intl (both), libgrapheme, utf8proc, graphemer,
go-uniseg, rust-unicode-segmentation, rust-icu4x (stable g/w/s), rust-icu4x-neo,
rust-finl-unicode, py-regex, py-grapheme, py-uniseg, linebreak-js, ref-grapheme (all 7).

### Glue fixes made in this run
- `driver/run.py`: `unicode_override` registry field, applied only when a harness
  reports no Unicode version; match recorded as "registry override". Used for
  formatjs (evidence: `tools/version_probe.py`, see `formatjs-intl-segmenter.md`).
- `driver/run.py`: SUMMARY.md gets an "Interpretation" footer pointing here and noting
  the LB25 tailoring in LineBreakTest ≤15.1.
- New tools: `tools/version_probe.py`, `tools/lb25_split.py`, `tools/rule_families.py`.

## NEW confirmed bugs

| library | one line | reproducer | tracker |
|---|---|---|---|
| unicode-linebreak 0.1.5 (Rust) | LB30 applied to East-Asian-wide OP (U+2329, U+FF08) and LB30b's `[ExtPict&Cn] × EM` clause missing; hidden because the crate's test skips `[999.0]`/`[30.22]` lines | `findings/repro/unicode-linebreak/` (`cargo run`; `output.txt`) | none found (7 issues, 4 PRs checked) |

## KNOWN

| library | issue | link |
|---|---|---|
| .NET StringInfo | GB9c not implemented (data 16.0, rules 15.0) | https://github.com/dotnet/runtime/issues/111546 |
| ICU4X `new_17_for_non_complex_scripts` | LB1 (SA Mn/Mc -> CM) not applied; test runs with `allow_lb1_violation` | https://github.com/unicode-org/icu4x/blob/bee8fe84a00a1d2a1678edc2609ed55389adf10c/components/segmenter/tests/spec_test.rs#L87 , https://github.com/unicode-org/icu4x/issues/8381 |
| uniseg `Step` | word/line breaks inside grapheme clusters impossible by API design | https://github.com/rivo/uniseg/blob/3a370411ca0621a6400fa85b155933f1140609d4/step_test.go#L88 |
| ICU4X stable line | default LB25 instead of the test file's Example 7 tailoring; own edited test file | components/segmenter/tests/testdata/LineBreakTest_15.1.txt ("THIS IS NOT LineBreakTest-15.1.0.txt"), #7828 |

## Stale data (informational; claims or ships an old Unicode version)

| library | Unicode | note |
|---|---|---|
| grapheme-splitter 1.0.4 | 10.0 | unmaintained since 2017 |
| py `grapheme` 0.6.0 | 13.0 | |
| graphemer 1.4.0 | 15.0 | unmaintained |
| libgrapheme 2.0.2 | 15.0 | fully conformant to 15.0 on all four kinds |
| go uniseg v0.4.7 | 15.0 | master already on 18.0 (unreleased) |
| unicode-linebreak 0.1.5 | 15.0 | dormant since 2023; PR #10 (16.0 tables) open |
| java.text, Temurin 21 | 15.0 | LTS, expected |
| ICU4X stable `LineSegmenter` | 15.1 rules | 17 behind `unstable` `new_17_*`, 18 behind `new_neo_*` |
| .NET 10 StringInfo | 16.0 data / 15.0 grapheme rules | see KNOWN |
| py `uniseg` 0.10.1 | 16.0 | |
| ICU4C/PHP intl/Node/Bun (ICU 78.3), ICU4X stable g/w/s, unicode-segmentation 1.13.3, JDK 26, formatjs 12.3.5 | 17.0 | one version behind 18.0 (released 2026-06) |
| Up to date (18.0) | — | icu4j 79.1, utf8proc 2.12.0, linebreak-js 2.2.0, finl_unicode 1.5.1, regex 2026.12.6, ICU4X `new_neo_*` |

Currency vs 18.0 grapheme: every 17.0 impl fails exactly the 10 GB9c cases (the 18.0
GB9c rewrite: ConjunctLinker ConjunctExtender* × LinkingConsonant); ≤15.0 impls fail
26 cases (31 positions, GB9c + 1 GB999). GB11 and GB12/13 have zero failures in every
impl at every version except grapheme-splitter (GB11, version lag).

## AI-contribution policy (NEW bugs only)

| project | repo CONTRIBUTING.md | AI_POLICY.md / AI_USAGE_POLICY.md | .github/CONTRIBUTING.md | org-level (`<owner>/.github`, `<owner>/organization`) | AI-written, disclosed issue allowed? |
|---|---|---|---|---|---|
| axelf4/unicode-linebreak | none | none | none | owner is a user account; no `axelf4/.github` or `axelf4/organization` repo | yes — no policy prohibits it; disclose AI assistance in the issue. Repo inactive since 2023-07, so a response is unlikely |

Nothing was filed, posted or committed.
