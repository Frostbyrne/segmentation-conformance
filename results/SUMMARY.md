# Segmentation conformance summary

Test data: Unicode 13.0.0, 14.0.0, 15.0.0, 15.1.0, 16.0.0, 17.0.0, 18.0.0 (`data/SHA256SUMS`). Latest = 18.0.0.

**Native** = the test file matching the Unicode version the implementation reports; this is the conformance verdict. Failures against other versions are version skew, not bugs. **Currency** = pass rate against the latest version.

Pass rate = cases whose interior boundary set equals the expected set (offsets in code points).

## Native conformance

| impl | reports | version used | grapheme | word | sentence | line |
|---|---|---|---|---|---|---|
| bun-intl-segmenter | Bun 1.4.5 Intl.Segmenter (JavaScriptCore d6375c72affe0f70222cdcb45012b10f0bf3a9d5; ICU 78.3) locale und->en-US / Unicode 17.0 | 17.0.0 (exact) | 100% | 100% | 100% | n/a |
| dotnet-stringinfo | System.Globalization.StringInfo.GetNextTextElementLength (.NET 10.0.9, runtime 10.0.9) / Unicode 16.0 | 16.0.0 (exact) | 99.36% (7 fail) | n/a | n/a | n/a |
| dotnet-textelementenumerator | System.Globalization.StringInfo.GetTextElementEnumerator (.NET 10.0.9, runtime 10.0.9) / Unicode 16.0 | 16.0.0 (exact) | 99.36% (7 fail) | n/a | n/a | n/a |
| formatjs-intl-segmenter | @formatjs/intl-segmenter 12.3.5 (on Node v22.23.4) / Unicode  | 17.0.0 (registry override 17.0.0 (exact)) | 100% | 100% | 100% | n/a |
| go-uniseg-step | github.com/rivo/uniseg v0.4.7 (combined StepString) / Unicode 15.0.0 | 15.0.0 (exact) | 100% | 99.95% (1 fail) | 100% | 95.88% (315 fail) |
| go-uniseg | github.com/rivo/uniseg v0.4.7 (standalone First*InString) / Unicode 15.0.0 | 15.0.0 (exact) | 100% | 100% | 100% | 100% |
| grapheme-splitter | grapheme-splitter 1.0.4 / Unicode 10.0.0 | 13.0.0 (nearest-higher (reported 10.0.0)) | 99.17% (5 fail) | n/a | n/a | n/a |
| graphemer | graphemer 1.4.0 / Unicode 15.0.0 | 15.0.0 (exact) | 100% | n/a | n/a | n/a |
| icu4c | ICU4C 78.3 (system libicu, ubrk root locale) / Unicode 17.0 | 17.0.0 (exact) | 100% | 100% | 100% | 100% |
| icu4j | ICU4J 79.1.0.0 com.ibm.icu.text.BreakIterator (ULocale.ROOT) on Java 21.0.13.1+2-LTS / Unicode 18.0 | 18.0.0 (exact) | 100% | 100% | 100% | 100% |
| java-text-jdk21 | java.text.BreakIterator (Locale.ROOT) Temurin-21.0.13.1+2 21.0.13.1+2-LTS / Unicode 15.0 | 15.0.0 (exact) | 100% | 79.05% (382 fail) | 77.89% (111 fail) | 62.88% (2841 fail) |
| java-text-jdk26 | java.text.BreakIterator (Locale.ROOT) Arch Linux 26.0.2 / Unicode 17.0 | 17.0.0 (exact) | 100% | 77.83% (431 fail) | 77.34% (116 fail) | 62.26% (7299 fail) |
| libgrapheme | libgrapheme 2.0.2 / Unicode 15.0.0 | 15.0.0 (exact) | 100% | 100% | 100% | 100% |
| linebreak-js | linebreak 2.2.0 (on Node v22.23.4) / Unicode 18.0.0 | 18.0.0 (exact) | n/a | n/a | n/a | 100% |
| node-intl-segmenter | Node v22.23.4 Intl.Segmenter (V8 12.4.254.21-node.57; ICU 78.3) locale und->en-US / Unicode 17.0 | 17.0.0 (exact) | 100% | 100% | 100% | n/a |
| php-intl-breakiterator | PHP 8.5.8 ext/intl IntlBreakIterator(root) (ICU 78.3, data 78.3) / Unicode 17.0 | 17.0.0 (exact) | 100% | 100% | 100% | 100% |
| php-intl-grapheme_str_split | PHP 8.5.8 ext/intl grapheme_str_split (ICU 78.3, data 78.3) / Unicode 17.0 | 17.0.0 (exact) | 100% | n/a | n/a | n/a |
| py-grapheme | grapheme (PyPI) 0.6.0 / Unicode 13.0.0 | 13.0.0 (exact) | 100% | n/a | n/a | n/a |
| py-regex | regex (PyPI) 2026.12.6 (module __version__ 2026.12.2) / Unicode 18.0.0 | 18.0.0 (exact) | 100% | 100% | n/a | n/a |
| py-uniseg | uniseg (PyPI) 0.10.1 / Unicode 16.0.0 | 16.0.0 (exact) | 100% | 100% | 100% | 100% |
| ref-grapheme-13.0.0 | ref-grapheme (pure Python UAX29 reference, data 13.0.0) / Unicode 13.0.0 | 13.0.0 (exact) | 100% | n/a | n/a | n/a |
| ref-grapheme-14.0.0 | ref-grapheme (pure Python UAX29 reference, data 14.0.0) / Unicode 14.0.0 | 14.0.0 (exact) | 100% | n/a | n/a | n/a |
| ref-grapheme-15.0.0 | ref-grapheme (pure Python UAX29 reference, data 15.0.0) / Unicode 15.0.0 | 15.0.0 (exact) | 100% | n/a | n/a | n/a |
| ref-grapheme-15.1.0 | ref-grapheme (pure Python UAX29 reference, data 15.1.0) / Unicode 15.1.0 | 15.1.0 (exact) | 100% | n/a | n/a | n/a |
| ref-grapheme-16.0.0 | ref-grapheme (pure Python UAX29 reference, data 16.0.0) / Unicode 16.0.0 | 16.0.0 (exact) | 100% | n/a | n/a | n/a |
| ref-grapheme-17.0.0 | ref-grapheme (pure Python UAX29 reference, data 17.0.0) / Unicode 17.0.0 | 17.0.0 (exact) | 100% | n/a | n/a | n/a |
| ref-grapheme | ref-grapheme (pure Python UAX29 reference, data 18.0.0) / Unicode 18.0.0 | 18.0.0 (exact) | 100% | n/a | n/a | n/a |
| rust-finl-unicode | finl_unicode 1.5.1 (Rust crate) / Unicode 18.0.0 | 18.0.0 (exact) | 100% | n/a | n/a | n/a |
| rust-icu4x-line-noncomplex | icu_segmenter 2.4.0 (ICU4X, LineSegmenter::new_for_non_complex_scripts) / Unicode 15.1.0 | 15.1.0 (exact) | n/a | n/a | n/a | 99.67% (34 fail) |
| rust-icu4x-line | icu_segmenter 2.4.0 (ICU4X, LineSegmenter::new_auto, default options) / Unicode 15.1.0 | 15.1.0 (exact) | n/a | n/a | n/a | 99.67% (34 fail) |
| rust-icu4x-line17 | icu_segmenter 2.4.0 (ICU4X, `unstable` LineSegmenter::new_17_for_non_complex_scripts, V3 data) / Unicode 17.0.0 | 17.0.0 (exact) | n/a | n/a | n/a | 99.95% (10 fail) |
| rust-icu4x-neo | icu_segmenter 2.4.0 (ICU4X, `unstable` new_neo* V2 data) / Unicode 18.0.0 | 18.0.0 (exact) | 100% | 100% | 100% | 100% |
| rust-icu4x | icu_segmenter 2.4.0 (ICU4X, compiled data, stable constructors) / Unicode 17.0.0 | 17.0.0 (exact) | 100% | 100% | 100% | n/a |
| rust-unicode-linebreak | unicode-linebreak 0.1.5 (Rust crate) / Unicode 15.0.0 | 15.0.0 (exact) | n/a | n/a | n/a | 99.23% (59 fail) |
| rust-unicode-segmentation | unicode-segmentation 1.13.3 (Rust crate) / Unicode 17.0.0 | 17.0.0 (exact) | 100% | 100% | 100% | n/a |
| utf8proc | utf8proc 2.12.0 / Unicode 18.0.0 | 18.0.0 (exact) | 100% | n/a | n/a | n/a |

## Currency (vs Unicode 18.0.0)

| impl | grapheme | word | sentence | line |
|---|---|---|---|---|
| bun-intl-segmenter | 98.83% (10 fail) | 100% | 100% | n/a |
| dotnet-stringinfo | 96.95% (26 fail) | n/a | n/a | n/a |
| dotnet-textelementenumerator | 96.95% (26 fail) | n/a | n/a | n/a |
| formatjs-intl-segmenter | 98.83% (10 fail) | 100% | 100% | n/a |
| go-uniseg-step | 96.95% (26 fail) | 99.69% (6 fail) | 100% | 89.33% (2065 fail) |
| go-uniseg | 96.95% (26 fail) | 99.74% (5 fail) | 99.22% (4 fail) | 95.22% (924 fail) |
| grapheme-splitter | 96.60% (29 fail) | n/a | n/a | n/a |
| graphemer | 96.95% (26 fail) | n/a | n/a | n/a |
| icu4c | 98.83% (10 fail) | 100% | 100% | 99.84% (31 fail) |
| icu4j | 100% | 100% | 100% | 100% |
| java-text-jdk21 | 96.95% (26 fail) | 77.83% (431 fail) | 77.34% (116 fail) | 62.26% (7302 fail) |
| java-text-jdk26 | 98.83% (10 fail) | 77.83% (431 fail) | 77.34% (116 fail) | 62.26% (7302 fail) |
| libgrapheme | 96.95% (26 fail) | 99.79% (4 fail) | 100% | 94.58% (1048 fail) |
| linebreak-js | n/a | n/a | n/a | 100% |
| node-intl-segmenter | 98.83% (10 fail) | 100% | 100% | n/a |
| php-intl-breakiterator | 98.83% (10 fail) | 100% | 100% | 99.84% (31 fail) |
| php-intl-grapheme_str_split | 98.83% (10 fail) | n/a | n/a | n/a |
| py-grapheme | 96.95% (26 fail) | n/a | n/a | n/a |
| py-regex | 100% | 100% | n/a | n/a |
| py-uniseg | 97.89% (18 fail) | 99.90% (2 fail) | 100% | 99.81% (36 fail) |
| ref-grapheme-13.0.0 | 96.95% (26 fail) | n/a | n/a | n/a |
| ref-grapheme-14.0.0 | 96.95% (26 fail) | n/a | n/a | n/a |
| ref-grapheme-15.0.0 | 96.95% (26 fail) | n/a | n/a | n/a |
| ref-grapheme-15.1.0 | 97.77% (19 fail) | n/a | n/a | n/a |
| ref-grapheme-16.0.0 | 97.89% (18 fail) | n/a | n/a | n/a |
| ref-grapheme-17.0.0 | 98.83% (10 fail) | n/a | n/a | n/a |
| ref-grapheme | 100% | n/a | n/a | n/a |
| rust-finl-unicode | 100% | n/a | n/a | n/a |
| rust-icu4x-line-noncomplex | n/a | n/a | n/a | 98.30% (328 fail) |
| rust-icu4x-line | n/a | n/a | n/a | 98.30% (328 fail) |
| rust-icu4x-line17 | n/a | n/a | n/a | 99.79% (40 fail) |
| rust-icu4x-neo | 100% | 100% | 100% | 100% |
| rust-icu4x | 98.83% (10 fail) | 100% | 100% | n/a |
| rust-unicode-linebreak | n/a | n/a | n/a | 94.23% (1117 fail) |
| rust-unicode-segmentation | 98.83% (10 fail) | 100% | 100% | n/a |
| utf8proc | 100% | n/a | n/a | n/a |

## Matrix: impl x kind x version

`*` marks the native version.

| impl | kind | 13.0.0 | 14.0.0 | 15.0.0 | 15.1.0 | 16.0.0 | 17.0.0 | 18.0.0 |
|---|---|---|---|---|---|---|---|---|
| bun-intl-segmenter | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| bun-intl-segmenter | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| bun-intl-segmenter | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| dotnet-stringinfo | grapheme | 100.0 | 100.0 | 100.0 | 99.4 | 99.4* | 97.8 | 97.0 |
| dotnet-textelementenumerator | grapheme | 100.0 | 100.0 | 100.0 | 99.4 | 99.4* | 97.8 | 97.0 |
| formatjs-intl-segmenter | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| formatjs-intl-segmenter | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| formatjs-intl-segmenter | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| go-uniseg-step | grapheme | 100.0 | 100.0 | 100.0* | 99.4 | 99.4 | 97.8 | 97.0 |
| go-uniseg-step | word | 99.9 | 99.9 | 99.9* | 99.8 | 99.8 | 99.7 | 99.7 |
| go-uniseg-step | sentence | 100.0 | 100.0 | 100.0* | 100.0 | 100.0 | 100.0 | 100.0 |
| go-uniseg-step | line | 95.9 | 95.9 | 95.9* | 89.0 | 89.3 | 89.3 | 89.3 |
| go-uniseg | grapheme | 100.0 | 100.0 | 100.0* | 99.4 | 99.4 | 97.8 | 97.0 |
| go-uniseg | word | 100.0 | 100.0 | 100.0* | 99.9 | 99.9 | 99.7 | 99.7 |
| go-uniseg | sentence | 100.0 | 100.0 | 100.0* | 99.2 | 99.2 | 99.2 | 99.2 |
| go-uniseg | line | 100.0 | 100.0 | 100.0* | 94.2 | 95.0 | 95.3 | 95.2 |
| grapheme-splitter | grapheme | 99.2* | 99.2 | 99.2 | 99.0 | 98.9 | 97.4 | 96.6 |
| graphemer | grapheme | 100.0 | 100.0 | 100.0* | 99.4 | 99.4 | 97.8 | 97.0 |
| icu4c | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| icu4c | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| icu4c | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| icu4c | line | 99.6 | 99.6 | 99.6 | 99.7 | 100.0 | 100.0* | 99.8 |
| icu4j | grapheme | 99.8 | 99.8 | 99.8 | 99.6 | 99.5 | 99.5 | 100.0* |
| icu4j | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0 | 100.0* |
| icu4j | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* |
| icu4j | line | 99.5 | 99.5 | 99.5 | 99.6 | 99.9 | 100.0 | 100.0* |
| java-text-jdk21 | grapheme | 100.0 | 100.0 | 100.0* | 99.4 | 99.4 | 97.8 | 97.0 |
| java-text-jdk21 | word | 79.0 | 79.0 | 79.0* | 79.0 | 79.0 | 77.8 | 77.8 |
| java-text-jdk21 | sentence | 77.9 | 77.9 | 77.9* | 77.3 | 77.3 | 77.3 | 77.3 |
| java-text-jdk21 | line | 62.9 | 62.9 | 62.9* | 61.6 | 61.8 | 62.3 | 62.3 |
| java-text-jdk26 | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| java-text-jdk26 | word | 79.0 | 79.0 | 79.0 | 79.0 | 79.0 | 77.8* | 77.8 |
| java-text-jdk26 | sentence | 77.9 | 77.9 | 77.9 | 77.3 | 77.3 | 77.3* | 77.3 |
| java-text-jdk26 | line | 62.9 | 62.9 | 62.9 | 61.6 | 61.8 | 62.3* | 62.3 |
| libgrapheme | grapheme | 100.0 | 100.0 | 100.0* | 99.4 | 99.4 | 97.8 | 97.0 |
| libgrapheme | word | 100.0 | 100.0 | 100.0* | 99.9 | 99.9 | 99.8 | 99.8 |
| libgrapheme | sentence | 100.0 | 100.0 | 100.0* | 100.0 | 100.0 | 100.0 | 100.0 |
| libgrapheme | line | 100.0 | 100.0 | 100.0* | 94.2 | 95.0 | 94.6 | 94.6 |
| linebreak-js | line | 99.5 | 99.5 | 99.5 | 99.6 | 99.9 | 100.0 | 100.0* |
| node-intl-segmenter | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| node-intl-segmenter | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| node-intl-segmenter | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| php-intl-breakiterator | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| php-intl-breakiterator | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| php-intl-breakiterator | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| php-intl-breakiterator | line | 99.6 | 99.6 | 99.6 | 99.7 | 100.0 | 100.0* | 99.8 |
| php-intl-grapheme_str_split | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| py-grapheme | grapheme | 100.0* | 100.0 | 100.0 | 99.4 | 99.4 | 97.8 | 97.0 |
| py-regex | grapheme | 99.8 | 99.8 | 99.8 | 99.6 | 99.5 | 99.5 | 100.0* |
| py-regex | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0 | 100.0* |
| py-uniseg | grapheme | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 98.8 | 97.9 |
| py-uniseg | word | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 99.9 | 99.9 |
| py-uniseg | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 | 100.0 |
| py-uniseg | line | 99.6 | 99.6 | 99.6 | 99.7 | 100.0* | 99.9 | 99.8 |
| ref-grapheme-13.0.0 | grapheme | 100.0* | 100.0 | 100.0 | 99.4 | 99.4 | 97.8 | 97.0 |
| ref-grapheme-14.0.0 | grapheme | 100.0 | 100.0* | 100.0 | 99.4 | 99.4 | 97.8 | 97.0 |
| ref-grapheme-15.0.0 | grapheme | 100.0 | 100.0 | 100.0* | 99.4 | 99.4 | 97.8 | 97.0 |
| ref-grapheme-15.1.0 | grapheme | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 | 98.7 | 97.8 |
| ref-grapheme-16.0.0 | grapheme | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 98.8 | 97.9 |
| ref-grapheme-17.0.0 | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| ref-grapheme | grapheme | 99.8 | 99.8 | 99.8 | 99.6 | 99.5 | 99.5 | 100.0* |
| rust-finl-unicode | grapheme | 99.8 | 99.8 | 99.8 | 99.6 | 99.5 | 99.5 | 100.0* |
| rust-icu4x-line-noncomplex | line | 99.5 | 99.5 | 99.5 | 99.7* | 99.4 | 98.4 | 98.3 |
| rust-icu4x-line | line | 99.5 | 99.5 | 99.5 | 99.7* | 99.4 | 98.4 | 98.3 |
| rust-icu4x-line17 | line | 99.6 | 99.6 | 99.6 | 99.7 | 100.0 | 99.9* | 99.8 |
| rust-icu4x-neo | grapheme | 99.8 | 99.8 | 99.8 | 99.6 | 99.5 | 99.5 | 100.0* |
| rust-icu4x-neo | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0 | 100.0* |
| rust-icu4x-neo | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* |
| rust-icu4x-neo | line | 99.5 | 99.5 | 99.5 | 99.6 | 99.9 | 100.0 | 100.0* |
| rust-icu4x | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| rust-icu4x | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| rust-icu4x | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| rust-unicode-linebreak | line | 99.2 | 99.2 | 99.2* | 93.5 | 94.5 | 94.3 | 94.2 |
| rust-unicode-segmentation | grapheme | 99.8 | 99.8 | 99.8 | 99.9 | 99.9 | 100.0* | 98.8 |
| rust-unicode-segmentation | word | 99.9 | 99.9 | 99.9 | 99.9 | 99.9 | 100.0* | 100.0 |
| rust-unicode-segmentation | sentence | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0* | 100.0 |
| utf8proc | grapheme | 99.8 | 99.8 | 99.8 | 99.6 | 99.5 | 99.5 | 100.0* |

## Failures by rule family (native version)

Per rule: cases exercising it (pass %) and the number of disagreeing positions whose expected status was decided by that rule. Only rules with failures shown.

### dotnet-stringinfo / grapheme @ 16.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| GB9c | Indic conjunct (InCB) | 7 | 0.0 | 8 |
| GB9 | x Extend/ZWJ | 600 | 98.8 | 0 |

### dotnet-textelementenumerator / grapheme @ 16.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| GB9c | Indic conjunct (InCB) | 7 | 0.0 | 8 |
| GB9 | x Extend/ZWJ | 600 | 98.8 | 0 |

### go-uniseg-step / word @ 15.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| WB999 | otherwise break | 1419 | 99.9 | 1 |
| WB4 | ignore Extend/Format/ZWJ | 1020 | 99.9 | 0 |
| WB16 | regional indicators | 4 | 75.0 | 0 |

### go-uniseg-step / line @ 15.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB18 | SP / | 2622 | 90.4 | 254 |
| LB31 | otherwise break | 1229 | 94.1 | 60 |
| LB8 | ZW SP* / | 162 | 96.9 | 2 |
| LB20 | CB | 123 | 97.6 | 2 |
| LB4 | BK ! | 173 | 97.1 | 0 |
| LB5 | CR/LF/NL | 519 | 97.1 | 0 |
| LB6 | x hard break | 673 | 98.8 | 0 |
| LB7 | x SP/ZW | 3756 | 94.6 | 0 |
| LB8a | ZWJ x | 127 | 96.9 | 0 |
| LB9 | combining marks | 3205 | 96.9 | 0 |
| LB11 | WJ | 235 | 99.1 | 0 |
| LB12a | x GL | 81 | 98.8 | 0 |
| LB13 | x EX/CL/CP/SY | 941 | 98.7 | 0 |
| LB14 | OP SP* x | 345 | 99.4 | 0 |
| LB19 | quotes | 136 | 99.3 | 0 |
| LB21 | x BA/HY/NS, BB x | 364 | 98.9 | 0 |
| LB22 | x IN | 75 | 98.7 | 0 |
| LB23 | letters/digits | 31 | 96.8 | 0 |
| LB24 | PR/PO with letters | 62 | 96.8 | 0 |
| LB28 | AL x AL | 193 | 95.9 | 0 |
| LB30 | AL/NU x OP, CP x AL | 74 | 95.9 | 0 |

### grapheme-splitter / grapheme @ 13.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| GB11 | emoji ZWJ sequence | 4 | 0.0 | 4 |
| GB9 | x Extend/ZWJ | 304 | 98.4 | 2 |
| GB999 | otherwise break | 306 | 99.3 | 0 |

### java-text-jdk21 / word @ 15.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| WB4 | ignore Extend/Format/ZWJ | 1020 | 75.9 | 156 |
| WB13b | ExtendNumLet x | 100 | 15.0 | 83 |
| WB999 | otherwise break | 1419 | 81.7 | 82 |
| WB13a | x ExtendNumLet | 86 | 17.4 | 71 |
| WB6 | letter x Mid letter | 43 | 32.6 | 29 |
| WB7 | letter Mid x letter | 43 | 32.6 | 29 |
| WB11 | digit Mid x digit | 31 | 51.6 | 15 |
| WB12 | digit x Mid digit | 31 | 51.6 | 15 |
| WB3b | break before newlines | 166 | 90.4 | 7 |
| WB3c | ZWJ x ExtPict | 9 | 33.3 | 5 |
| WB16 | regional indicators | 4 | 0.0 | 5 |
| WB3a | break after newlines | 174 | 94.8 | 3 |
| WB7a | Hebrew x ' | 3 | 0.0 | 3 |
| WB15 | regional indicators (sot) | 3 | 0.0 | 3 |

### java-text-jdk21 / sentence @ 15.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| SB4 | break after ParaSep | 92 | 0.0 | 93 |
| SB11 | break after sentence end | 36 | 69.4 | 11 |
| SB9 | SATerm x Close/Sp | 38 | 78.9 | 3 |
| SB5 | ignore Extend/Format | 243 | 92.6 | 2 |
| SB8 | ATerm ... x Lower | 16 | 87.5 | 2 |
| SB8a | SATerm x SContinue | 14 | 85.7 | 2 |
| SB998 | otherwise no break | 349 | 85.7 | 2 |
| SB3 | CR x LF | 2 | 50.0 | 0 |

### java-text-jdk21 / line @ 15.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB7 | x SP/ZW | 3756 | 60.6 | 666 |
| LB13 | x EX/CL/CP/SY | 941 | 36.2 | 541 |
| LB31 | otherwise break | 1229 | 50.9 | 519 |
| LB18 | SP / | 2622 | 64.6 | 445 |
| LB5 | CR/LF/NL | 519 | 60.5 | 147 |
| LB4 | BK ! | 173 | 19.1 | 140 |
| LB8 | ZW SP* / | 162 | 20.4 | 129 |
| LB14 | OP SP* x | 345 | 46.7 | 118 |
| LB9 | combining marks | 3205 | 58.3 | 101 |
| LB21 | x BA/HY/NS, BB x | 364 | 67.0 | 95 |
| LB20 | CB | 123 | 26.0 | 88 |
| LB30 | AL/NU x OP, CP x AL | 74 | 1.4 | 81 |
| LB6 | x hard break | 673 | 81.9 | 32 |
| LB22 | x IN | 75 | 54.7 | 32 |
| LB19 | quotes | 136 | 77.2 | 26 |
| LB28 | AL x AL | 193 | 51.8 | 26 |
| LB24 | PR/PO with letters | 62 | 62.9 | 21 |
| LB16 | CL/CP SP* x NS | 22 | 9.1 | 20 |
| LB12a | x GL | 81 | 74.1 | 14 |
| LB15 | QU SP* x OP (old) | 13 | 15.4 | 13 |
| LB29 | IS x AL | 12 | 0.0 | 12 |
| LB26 | Korean syllable blocks | 23 | 56.5 | 10 |
| LB25 | numbers | 30 | 76.7 | 9 |
| LB23 | letters/digits | 31 | 77.4 | 5 |
| LB11 | WJ | 235 | 88.1 | 4 |
| LB12 | GL x | 80 | 83.8 | 4 |
| LB27 | Korean + PR/PO | 22 | 81.8 | 4 |
| LB17 | B2 SP* x B2 | 5 | 40.0 | 3 |
| LB30a | regional indicators | 6 | 50.0 | 2 |
| LB8a | ZWJ x | 127 | 83.5 | 1 |
| LB21a | Hebrew + hyphen | 1 | 0.0 | 1 |

### java-text-jdk26 / word @ 17.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| WB4 | ignore Extend/Format/ZWJ | 1086 | 74.5 | 161 |
| WB13b | ExtendNumLet x | 102 | 14.7 | 85 |
| WB999 | otherwise break | 1497 | 81.2 | 84 |
| WB13a | x ExtendNumLet | 88 | 17.0 | 73 |
| WB6 | letter x Mid letter | 49 | 28.6 | 35 |
| WB7 | letter Mid x letter | 49 | 28.6 | 35 |
| WB5 | letter x letter | 69 | 65.2 | 23 |
| WB11 | digit Mid x digit | 31 | 51.6 | 15 |
| WB12 | digit x Mid digit | 31 | 51.6 | 15 |
| WB9 | letter x digit | 41 | 75.6 | 10 |
| WB3b | break before newlines | 172 | 90.7 | 7 |
| WB16 | regional indicators | 4 | 0.0 | 5 |
| WB3a | break after newlines | 180 | 95.0 | 3 |
| WB3c | ZWJ x ExtPict | 8 | 50.0 | 3 |
| WB7a | Hebrew x ' | 3 | 0.0 | 3 |
| WB15 | regional indicators (sot) | 3 | 0.0 | 3 |
| WB10 | digit x letter | 17 | 88.2 | 2 |
| WB8 | digit x digit | 12 | 91.7 | 1 |

### java-text-jdk26 / sentence @ 17.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| SB4 | break after ParaSep | 99 | 2.0 | 100 |
| SB11 | break after sentence end | 36 | 69.4 | 11 |
| SB9 | SATerm x Close/Sp | 46 | 71.7 | 3 |
| SB5 | ignore Extend/Format | 248 | 91.1 | 2 |
| SB8 | ATerm ... x Lower | 16 | 87.5 | 2 |
| SB8a | SATerm x SContinue | 14 | 85.7 | 2 |
| SB998 | otherwise no break | 359 | 84.7 | 2 |
| SB3 | CR x LF | 6 | 66.7 | 0 |

### java-text-jdk26 / line @ 17.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB31 | otherwise break | 3247 | 40.4 | 1816 |
| LB7 | x SP/ZW | 9602 | 61.5 | 1406 |
| LB18 | SP / | 7251 | 67.4 | 1291 |
| LB13 | x EX/CL/CP/SY | 1717 | 37.4 | 1007 |
| LB5 | CR/LF/NL | 832 | 59.9 | 227 |
| LB19a | East Asian quotes | 219 | 4.1 | 224 |
| LB4 | BK ! | 279 | 19.7 | 222 |
| LB8 | ZW SP* / | 267 | 20.6 | 211 |
| LB14 | OP SP* x | 536 | 48.1 | 207 |
| LB9 | combining marks | 8933 | 58.9 | 196 |
| LB21 | x BA/HY/NS, BB x | 918 | 75.4 | 186 |
| LB15b | final quote Pf | 265 | 37.0 | 165 |
| LB15d | x IS | 289 | 34.6 | 161 |
| LB20 | CB | 205 | 20.5 | 160 |
| LB15a | initial quote Pi | 220 | 49.1 | 110 |
| LB30 | AL/NU x OP, CP x AL | 96 | 1.0 | 103 |
| LB22 | x IN | 232 | 66.4 | 74 |
| LB24 | PR/PO with letters | 208 | 66.3 | 67 |
| LB28 | AL x AL | 418 | 67.0 | 47 |
| LB6 | x hard break | 1092 | 85.8 | 42 |
| LB20a | word-initial hyphen | 42 | 0.0 | 42 |
| LB16 | CL/CP SP* x NS | 42 | 14.3 | 36 |
| LB19 | quotes | 228 | 82.5 | 33 |
| LB25 | numbers | 47 | 44.7 | 30 |
| LB11 | WJ | 385 | 86.5 | 26 |
| LB29 | IS x AL | 20 | 0.0 | 20 |
| LB12 | GL x | 240 | 88.8 | 18 |
| LB12a | x GL | 244 | 88.5 | 17 |
| LB26 | Korean syllable blocks | 23 | 56.5 | 10 |
| LB27 | Korean + PR/PO | 42 | 76.2 | 10 |
| LB23 | letters/digits | 54 | 85.2 | 5 |
| LB17 | B2 SP* x B2 | 5 | 40.0 | 3 |
| LB30a | regional indicators | 6 | 50.0 | 2 |
| LB8a | ZWJ x | 205 | 81.5 | 1 |
| LB21a | Hebrew + hyphen | 1 | 0.0 | 1 |
| LB15c | SP / IS NU | 2 | 0.0 | 0 |
| LB28a | Brahmic orthographic syllables (AK/AP/AS) | 24 | 87.5 | 0 |

### rust-icu4x-line-noncomplex / line @ 15.1.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB31 | otherwise break | 1808 | 98.1 | 34 |
| LB7 | x SP/ZW | 5067 | 99.8 | 0 |
| LB9 | combining marks | 4428 | 99.8 | 0 |
| LB13 | x EX/CL/CP/SY | 1088 | 98.7 | 0 |
| LB14 | OP SP* x | 402 | 99.5 | 0 |
| LB18 | SP / | 3577 | 99.8 | 0 |
| LB21 | x BA/HY/NS, BB x | 417 | 99.0 | 0 |
| LB24 | PR/PO with letters | 62 | 96.8 | 0 |
| LB25 | numbers | 30 | 96.7 | 0 |
| LB28 | AL x AL | 203 | 98.5 | 0 |

### rust-icu4x-line / line @ 15.1.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB31 | otherwise break | 1808 | 98.1 | 34 |
| LB7 | x SP/ZW | 5067 | 99.8 | 0 |
| LB9 | combining marks | 4428 | 99.8 | 0 |
| LB13 | x EX/CL/CP/SY | 1088 | 98.7 | 0 |
| LB14 | OP SP* x | 402 | 99.5 | 0 |
| LB18 | SP / | 3577 | 99.8 | 0 |
| LB21 | x BA/HY/NS, BB x | 417 | 99.0 | 0 |
| LB24 | PR/PO with letters | 62 | 96.8 | 0 |
| LB25 | numbers | 30 | 96.7 | 0 |
| LB28 | AL x AL | 203 | 98.5 | 0 |

### rust-icu4x-line17 / line @ 17.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB9 | combining marks | 8933 | 99.9 | 9 |
| LB28 | AL x AL | 418 | 99.8 | 1 |

### rust-unicode-linebreak / line @ 15.0.0

| rule | meaning | cases | pass % | failing positions |
|---|---|---|---|---|
| LB31 | otherwise break | 1229 | 95.3 | 58 |
| LB30b | emoji modifier | 4 | 75.0 | 1 |
| LB4 | BK ! | 173 | 99.4 | 0 |
| LB5 | CR/LF/NL | 519 | 99.4 | 0 |
| LB7 | x SP/ZW | 3756 | 99.8 | 0 |
| LB8 | ZW SP* / | 162 | 99.4 | 0 |
| LB8a | ZWJ x | 127 | 99.2 | 0 |
| LB9 | combining marks | 3205 | 99.5 | 0 |
| LB13 | x EX/CL/CP/SY | 941 | 98.4 | 0 |
| LB14 | OP SP* x | 345 | 98.6 | 0 |
| LB18 | SP / | 2622 | 99.7 | 0 |
| LB21 | x BA/HY/NS, BB x | 364 | 98.6 | 0 |
| LB24 | PR/PO with letters | 62 | 96.8 | 0 |
| LB25 | numbers | 30 | 96.7 | 0 |
| LB28 | AL x AL | 193 | 97.4 | 0 |

## Errors / crashes / timeouts

(none)

## Interpretation

Non-100% native cells are classified (bug / known / by design / test-file tailoring / stale data) in `findings/CLASSIFICATION.md`; per-library notes and reproducers are in `findings/`. Note: LineBreakTest.txt up to 15.1.0 uses the UAX #14 Example 7 regex tailoring of LB25, so an implementation of the default LB25 pair table fails a few dozen of those lines without being wrong (`tools/lb25_split.py`).
