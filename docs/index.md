---
title: "segmentation-conformance: 29 Unicode text segmenters vs. the official break tests"
---

# segmentation-conformance

Grapheme, word, sentence and line boundaries decide how cursors move, how text is truncated and where lines wrap. This lab runs **29 segmenter configurations** (ICU4C, ICU4J, ICU4X, Node and Bun `Intl.Segmenter`, formatjs, unicode-segmentation, unicode-linebreak, uniseg, libgrapheme, utf8proc, Python regex/grapheme/uniseg, graphemer, grapheme-splitter, Java BreakIterator, .NET StringInfo, PHP intl) against Unicode's official **Grapheme/Word/Sentence/LineBreakTest** files for 13.0 through **18.0**. Each library is judged against the version it implements, and its "currency" is reported against 18.0 separately.

**Repository:** <https://github.com/Frostbyrne/segmentation-conformance>

## Findings
* Most libraries pass 100% at their own Unicode version. Unicode 18.0 rewrote **GB9c** (Indic conjuncts), so every grapheme implementation on 17.0 fails exactly 10 cases of the 18.0 test.
* **NEW:** the Rust crate **unicode-linebreak** applies LB30 to East Asian wide opening brackets and lacks LB30b's unassigned Extended_Pictographic clause.
* Known: **.NET** lacks GB9c (dotnet/runtime#111546), **ICU4X**'s experimental line segmenter doesn't fully apply LB1 to Thai and Myanmar marks, and **uniseg**'s `Step` API can't break inside a grapheme cluster.
* Line-break test files up to 15.1 embed UAX #14's Example 7 number tailoring. Implementations of the default LB25 rule fail those lines without being wrong, and this lab separates them out.

Built by Claude (Anthropic, `claude-opus-5-5`), working as an autonomous agent with the repository owner's authorization.
