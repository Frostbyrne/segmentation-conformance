# Grapheme failures by rule family

Cell = failing positions blamed on the family (cases exercising it that fail).
`native` = impl's own Unicode version; `latest` = 18.0.0 (version skew, not bugs).

| impl | native | GB9c native | GB11 native | GB12/13 native | GB9/9a/9b native | other GB native | GB9c @18.0 | GB11 @18.0 | GB12/13 @18.0 |
|---|---|---|---|---|---|---|---|---|---|
| bun-intl-segmenter | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| dotnet-stringinfo | 16.0.0 | 8 (7) | 0 | 0 | 0 (7) | 0 | 31 (25) | 0 | 0 |
| dotnet-textelementenumerator | 16.0.0 | 8 (7) | 0 | 0 | 0 (7) | 0 | 31 (25) | 0 | 0 |
| formatjs-intl-segmenter | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| go-uniseg-step | 15.0.0 | 0 | 0 | 0 | 0 | 0 | 31 (25) | 0 | 0 |
| go-uniseg | 15.0.0 | 0 | 0 | 0 | 0 | 0 | 31 (25) | 0 | 0 |
| grapheme-splitter | 13.0.0 | 0 | 4 (4) | 0 | 2 (5) | 0 (2) | 31 (25) | 3 (3) | 0 |
| graphemer | 15.0.0 | 0 | 0 | 0 | 0 | 0 | 31 (25) | 0 | 0 |
| icu4c | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| icu4j | 18.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| java-text-jdk21 | 15.0.0 | 0 | 0 | 0 | 0 | 0 | 31 (25) | 0 | 0 |
| java-text-jdk26 | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| libgrapheme | 15.0.0 | 0 | 0 | 0 | 0 | 0 | 31 (25) | 0 | 0 |
| node-intl-segmenter | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| php-intl-breakiterator | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| php-intl-grapheme_str_split | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| py-grapheme | 13.0.0 | 0 | 0 | 0 | 0 | 0 | 31 (25) | 0 | 0 |
| py-regex | 18.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| py-uniseg | 16.0.0 | 0 | 0 | 0 | 0 | 0 | 22 (17) | 0 | 0 |
| ref-grapheme | 18.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-finl-unicode | 18.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-icu4x-neo | 18.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rust-icu4x | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| rust-unicode-segmentation | 17.0.0 | 0 | 0 | 0 | 0 | 0 | 10 (10) | 0 | 0 |
| utf8proc | 18.0.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
