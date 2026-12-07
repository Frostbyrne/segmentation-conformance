# github.com/rivo/uniseg v0.4.7 — KNOWN / by design (Step API)

- `go-uniseg` (standalone `First*InString`): 100% on all four kinds at 15.0.
- `go-uniseg-step` (combined `StepString` flags): grapheme/sentence 100%, word 1822/1823,
  line 7339/7654 at 15.0.
- Root cause: `Step` returns one grapheme cluster per call, so it can only report
  word/line boundaries at grapheme-cluster boundaries. UAX #14/#29 sometimes break
  inside a cluster (e.g. `#` U+1F3FB: EM is GCB=Extend but LB has no rule joining AL
  and EM; `SP ZWJ` after LB18). Checked: all 300 recorded line failures have every
  missing break strictly inside a grapheme cluster and no extra breaks.
- **KNOWN**: the maintainer skips word test case 1821 in `step_test.go`
  (`TestStepBytesWord`/`TestStepStringWord`) with the comment that the grapheme boundary
  does not line up with the word boundary; there is no Step line test. Same root cause.
  https://github.com/rivo/uniseg/blob/3a370411ca0621a6400fa85b155933f1140609d4/step_test.go#L88
- Stale data (informational): latest release v0.4.7 ships Unicode 15.0; `master`
  (merged PR #69 "unicode18", 2026-11-10) is on 18.0 but unreleased.
