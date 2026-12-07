# .NET 10 System.Globalization.StringInfo — KNOWN

- Impls: `dotnet-stringinfo` (`StringInfo.GetNextTextElementLength`),
  `dotnet-textelementenumerator` (`StringInfo.GetTextElementEnumerator`);
  Microsoft.NETCore.App 10.0.9, SDK 10.0.301 (system, not pinned).
- Version: .NET exposes no Unicode version; the harness probes character data
  (U+1C89, new in 16.0, is known; U+20C1, 17.0, is not) -> 16.0.
- Native verdict: grapheme 1086/1093 at 16.0. All 7 failures are GB9c
  (Indic conjunct break, added in Unicode 15.1): e.g. `0915 094D 0924` expected
  `[0,3]`, got `[0,2,3]` (GraphemeBreakTest-16.0.0 line 1108).
- Reproducer: `findings/repro/dotnet-gb9c.sh` (+ `dotnet-gb9c.output.txt`).
  Cross-checked: ref-grapheme 16.0.0 and Python `uniseg` 0.10.1 (Unicode 16.0) both give `[0,3]`.
- Status: **KNOWN** — dotnet/runtime#111546 "Support Grapheme Boundary Rule GB9c"
  (open, milestone Future, opened 2025-01-17). The runtime's own
  GraphemeBreakTest.cs skips rule `[9.3]`.
  https://github.com/dotnet/runtime/issues/111546
- Interpretation: character data is 16.0 but the grapheme rules are 15.0-era;
  "stale rules" rather than stale data.
