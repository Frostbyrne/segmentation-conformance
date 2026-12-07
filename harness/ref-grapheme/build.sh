#!/usr/bin/env bash
# ref-grapheme: pure Python (stdlib only), nothing to build. Verifies data + self-test.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd)
"$root/data/fetch.sh" >/dev/null
for v in 13.0.0 14.0.0 15.0.0 15.1.0 16.0.0 17.0.0 18.0.0; do
  nice -n 19 python3 -I "$here/ref_grapheme.py" --version "$v" --selftest
done
