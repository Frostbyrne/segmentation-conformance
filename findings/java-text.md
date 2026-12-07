# java.text.BreakIterator (JDK 21 Temurin, JDK 26 OpenJDK) — not a UAX #29/#14 claim

- Grapheme: 100% at native (JDK 21 = 15.0, no GB9c as expected; JDK 26 = 17.0).
- Word ~78%, sentence ~77%, line ~62% at native. The JDK javadoc only claims
  conformance for character (grapheme) boundaries: "conforms to the Unicode
  Consortium's Extended Grapheme Cluster breaks" (BreakIterator.java). Word,
  sentence and line iterators are JDK's own legacy rules. Informational, not a bug.
- Versions are probed from character data (the JDK has no Unicode-version API).
