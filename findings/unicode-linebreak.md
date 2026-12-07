# unicode-linebreak (Rust crate) 0.1.5 — NEW candidate bug

- Library: `unicode-linebreak` 0.1.5 (crates.io; latest release, identical to `master`
  829adeed, last push 2023-07-25). https://github.com/axelf4/unicode-linebreak
- Claimed version: `pub const UNICODE_VERSION: (u8, u8, u8) = (15, 0, 0);` (src/lib.rs)
- Native verdict: line 7595/7654 vs LineBreakTest-15.0.0 (59 failing cases).

## Classification of the 59 failures

| group | cases | verdict |
|---|---|---|
| default LB25 pair table vs the test file's LB25 regex tailoring (UAX #14 §8.2 Example 7), e.g. `} %`, `, 0`, `) $`, `% (` | 34 | not a bug (test-file tailoring; `tools/lb25_split.py`) |
| **LB30 East Asian exclusion missing**: `(AL\|HL\|NU) × OP` applied to OP with East_Asian_Width F/W/H (U+2329, U+FF08) | 24 | **bug** |
| **LB30b second clause missing**: `[\p{Extended_Pictographic}&\p{Cn}] × EM` | 1 | **bug** |

Both rules are in UAX #14 for 15.0 (and in every test file 13.0–18.0); the
crate's rule table (`gen-tables/src/main.rs`) has
`(AL | HL | NU) '×' OP, CP '×' (AL | HL | NU)` with no East-Asian-width
condition, and `EB '×' EM` only. The crate's own conformance test
(`tests/test_default.rs`) skips every test line whose comment contains
`[999.0]` or `[30.22]`, which is exactly the set that would expose both
omissions, so its CI cannot see them.

## Minimal reproducer (public API `linebreaks`)

`findings/repro/unicode-linebreak/` (Cargo project pinned to `=0.1.5`;
`cargo run`; output saved in `output.txt`). Byte offsets, end of text included:

| input | test-file line (15.0.0) | expected | got |
|---|---|---|---|
| `#` U+2329 | 125 `× 0023 ÷ 2329 ÷` | [1, 4] | [4] |
| `ab` U+FF08 U+30AF | 7611 `× 0061 × 0062 ÷ FF08 × 30AF ÷` | [2, 8] | [8] |
| U+1F02C U+1F3FF | 7681 `× 1F02C × 1F3FF ÷` | [8] | [4, 8] |

The same three lines are present unchanged in LineBreakTest-18.0.0 (lines 1579,
19257, 19371), so this is not version lag.

## Verification

- Official test lines: above (data/15.0.0/LineBreakTest.txt, sha256-pinned).
- ref-grapheme: not applicable (grapheme-only reference; the lines are line-break tests).
- Second libraries on the same Unicode version (15.0): libgrapheme 2.0.2 and
  go-uniseg v0.4.7 both return the expected boundaries (`[0,1,2] [0,2,4] [0,2]`
  in code points) and pass LineBreakTest-15.0.0 100%. ICU4C 78.3 and linebreak-js
  2.2.0 agree as well.
- Latest release / main: 0.1.5 is both. Open PR #10 (Unicode 16 tables, 2024) does not
  touch LB30/LB30b.
- Tracker (read-only, all 7 issues + 4 PRs listed): no duplicate. **NEW.**

## Draft issue (not filed)

Title: LB30 East Asian width exclusion and LB30b unassigned-ExtPict clause not implemented

> `linebreaks("#\u{2329}")` returns `[4]`; UAX #14 LB30 only forbids a break before
> OP when the OP is not East_Asian_Width F/W/H, so the expected result is `[1, 4]`
> (LineBreakTest-15.0.0 line 125). Same for U+FF08 (line 7611). LB30b's
> `[\p{Extended_Pictographic}&\p{Cn}] × EM` is also missing: `"\u{1F02C}\u{1F3FF}"`
> gives `[4, 8]`, expected `[8]` (line 7681). `tests/test_default.rs` skips lines
> containing `[999.0]` and `[30.22]`, which hides these cases. Found with an
> automated cross-implementation conformance harness; the report was drafted with AI
> assistance and checked by hand against the test file and three other implementations.

AI policy: no CONTRIBUTING / AI policy in the repo; owner is a user account
(no `axelf4/.github`). A disclosed AI-assisted issue is not prohibited. Note the
repo has had no maintainer activity since 2023-07.
