# grapheme-splitter 1.0.4 (npm) — stale data (informational)

Reports Unicode 10.0 (unmaintained since 2017). No test file < 13.0 exists, so the
driver uses 13.0.0 (nearest higher): 597/602. Failures: GB11 (ZWJ sequences of
Extended_Pictographic, e.g. `1F6D1 200D 1F6D1`, `2701 200D 2701`; the 10.0 rule only
joined Glue_After_Zwj / E_Base_GAZ) and GB9 (`0061 1F3FF`: emoji modifiers became
GCB=Extend in 11.0, the 10.0 rule only attached them to E_Base). Version lag, not a bug. Successor: graphemer (also stale, 15.0).
