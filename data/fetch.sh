#!/usr/bin/env bash
# Fetch UAX #29 / UAX #14 conformance test files (+ property data needed by
# the reference segmenter) for every pinned Unicode version, verify sha256.
#
#   data/fetch.sh            download missing files, verify against SHA256SUMS
#   data/fetch.sh --repin    (re)write SHA256SUMS from what is on disk (TOFU)
#
# Layout: data/<version>/{GraphemeBreakTest,WordBreakTest,SentenceBreakTest,
#   LineBreakTest}.txt, plus GraphemeBreakProperty.txt, DerivedCoreProperties.txt,
#   emoji-data.txt (property files for the reference grapheme segmenter), and
#   emoji-test.txt for the latest version only.
set -euo pipefail
cd "$(dirname "$0")"
BASE=https://www.unicode.org/Public
VERSIONS="13.0.0 14.0.0 15.0.0 15.1.0 16.0.0 17.0.0 18.0.0"
LATEST=18.0.0

get() {  # url dest
  local url=$1 dest=$2
  [[ -s $dest ]] && return 0
  mkdir -p "$(dirname "$dest")"
  echo "fetch $url"
  curl -fsSL --retry 3 -o "$dest.part" "$url"
  mv "$dest.part" "$dest"
}

for v in $VERSIONS; do
  for t in GraphemeBreakTest WordBreakTest SentenceBreakTest LineBreakTest; do
    get "$BASE/$v/ucd/auxiliary/$t.txt" "$v/$t.txt"
  done
  get "$BASE/$v/ucd/auxiliary/GraphemeBreakProperty.txt" "$v/GraphemeBreakProperty.txt"
  get "$BASE/$v/ucd/DerivedCoreProperties.txt" "$v/DerivedCoreProperties.txt"
  get "$BASE/$v/ucd/emoji/emoji-data.txt" "$v/emoji-data.txt"
done
get "$BASE/$LATEST/emoji/emoji-test.txt" "$LATEST/emoji-test.txt"

if [[ ${1:-} == --repin || ! -s SHA256SUMS ]]; then
  find . -mindepth 2 -name '*.txt' | sort | xargs sha256sum > SHA256SUMS
  echo "wrote SHA256SUMS ($(wc -l < SHA256SUMS) files)"
fi
sha256sum --quiet -c SHA256SUMS && echo "sha256 OK"
