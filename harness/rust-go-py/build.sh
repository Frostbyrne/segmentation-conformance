#!/usr/bin/env bash
# rust-go-py harness family: Rust (unicode-segmentation, unicode-linebreak, finl_unicode,
# icu_segmenter/ICU4X), Go (rivo/uniseg), Python (regex, grapheme, uniseg).
# Versions are pinned in rs/Cargo.toml (=x.y.z) + rs/Cargo.lock, go/go.mod + go.sum, requirements.txt.
# Caches live under .cache/ inside this directory; pass --clean to delete them after building
# (binaries in bin/ and the venv are kept).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"
mkdir -p bin
export CARGO_HOME="$here/.cache/cargo" CARGO_TARGET_DIR="$here/.cache/target"
export GOMODCACHE="$here/.cache/gomod" GOCACHE="$here/.cache/gobuild" GOPATH="$here/.cache/gopath"
export GOFLAGS=-modcacherw GOTOOLCHAIN=local

echo "== rust"; (cd rs && nice -n 19 cargo build --release --locked -j1 -q) && cp "$CARGO_TARGET_DIR/release/seg-rs" bin/
echo "== go";   (cd go && nice -n 19 go build -mod=readonly -trimpath -o ../bin/seg-go .)
echo "== python"
[ -x .venv/bin/python ] || nice -n 19 python3 -m venv .venv
nice -n 19 .venv/bin/pip install -q --disable-pip-version-check --only-binary=regex,uniseg -r requirements.txt

echo "== smoke"
for c in unicode-segmentation unicode-linebreak finl_unicode icu4x icu4x-line icu4x-line-noncomplex icu4x-neo icu4x-line17; do
  bin/seg-rs "$c" < smoke.jsonl | head -1
done
for c in uniseg uniseg-step; do bin/seg-go "$c" < smoke.jsonl | head -1; done
for c in regex grapheme uniseg; do .venv/bin/python -I py/seg_py.py "$c" < smoke.jsonl | head -1; done

if [ "${1:-}" = "--clean" ]; then rm -rf "$here/.cache"; echo "caches removed"; fi
