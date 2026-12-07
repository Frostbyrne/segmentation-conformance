#!/usr/bin/env bash
# Build/pin the c-js harness family. Re-runnable; outputs in vendor/ and build/ (regenerable).
set -euo pipefail
cd "$(dirname "$0")"
H=$PWD
LIBGRAPHEME_VER=2.0.2
LIBGRAPHEME_SHA256=a68bbddde76bd55ba5d64116ce5e42a13df045c81c0852de9ab60896aa143125
UTF8PROC_VER=2.12.0
UTF8PROC_SHA256=f564011d38b2888d583d510b08e69ffa15aa117155db1b9b49ef1dfe1fa25111
BUN_VER=1.4.5
BUN_SHA256=94559b3b528995a49452f9f2404cec74f2efd7d06e0a000a8cd214b02c3666eb
NICE="nice -n 19"
mkdir -p vendor build

fetch() { # url out sha
  if [ ! -f "$2" ]; then curl -fsSL "$1" -o "$2.part" && mv "$2.part" "$2"; fi
  if [ "$3" != PLACEHOLDER ]; then echo "$3  $2" | sha256sum -c - >/dev/null || { echo "sha256 mismatch $2"; sha256sum "$2"; exit 1; }; else sha256sum "$2"; fi
}

# --- libgrapheme (suckless) ---
fetch https://dl.suckless.org/libgrapheme/libgrapheme-$LIBGRAPHEME_VER.tar.gz vendor/libgrapheme-$LIBGRAPHEME_VER.tar.gz $LIBGRAPHEME_SHA256
if [ ! -f vendor/libgrapheme-$LIBGRAPHEME_VER/libgrapheme.a ]; then
  rm -rf vendor/libgrapheme-$LIBGRAPHEME_VER; mkdir -p vendor/libgrapheme-$LIBGRAPHEME_VER
  tar -xzf vendor/libgrapheme-$LIBGRAPHEME_VER.tar.gz -C vendor
  (cd vendor/libgrapheme-$LIBGRAPHEME_VER && ./configure >/dev/null 2>&1 || true; $NICE make -j1 libgrapheme.a >/dev/null)
fi

# --- utf8proc ---
fetch https://github.com/JuliaStrings/utf8proc/archive/refs/tags/v$UTF8PROC_VER.tar.gz vendor/utf8proc-$UTF8PROC_VER.tar.gz $UTF8PROC_SHA256
[ -d vendor/utf8proc-$UTF8PROC_VER ] || tar -xzf vendor/utf8proc-$UTF8PROC_VER.tar.gz -C vendor

# --- C harness (ICU4C system + libgrapheme + utf8proc) ---
$NICE cc -O2 -Wall -o build/seg_c src/seg_c.c vendor/utf8proc-$UTF8PROC_VER/utf8proc.c \
  -DUTF8PROC_STATIC -Ivendor/utf8proc-$UTF8PROC_VER -Ivendor/libgrapheme-$LIBGRAPHEME_VER \
  -DLIBGRAPHEME_VER="\"$LIBGRAPHEME_VER\"" \
  vendor/libgrapheme-$LIBGRAPHEME_VER/libgrapheme.a $(pkg-config --cflags --libs icu-uc icu-i18n)

# --- JS packages (pinned exact; lockfile committed) ---
(cd js && npm ci --no-audit --no-fund --ignore-scripts >/dev/null 2>&1 || npm install --no-audit --no-fund --ignore-scripts --save-exact >/dev/null)

# --- Bun (optional; pinned release binary) ---
if [ ! -x vendor/bun/bun ]; then
  fetch https://github.com/oven-sh/bun/releases/download/bun-v$BUN_VER/bun-linux-x64.zip vendor/bun-linux-x64-$BUN_VER.zip $BUN_SHA256
  mkdir -p vendor/bun && unzip -oqj vendor/bun-linux-x64-$BUN_VER.zip 'bun-linux-x64/bun' -d vendor/bun && rm -f vendor/bun-linux-x64-$BUN_VER.zip
fi
echo "c-js harness built"
