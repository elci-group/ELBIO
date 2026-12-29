#!/bin/bash
set -euo pipefail
export TEEF_TEXMAT=1 TEEF_TEXMAT_BANK="$PWD/field-maple-isolated-texmat.bin"
for k in 0 1; do
 for r in a b; do
  ./probe field-maple.tri "$k" > "native-$k-$r.log"
  sha256sum on.ppm off.ppm > "native-$k-$r.sha"
 done
 cmp "native-$k-a.sha" "native-$k-b.sha"
done
ulimit -c 0
if TEEF_TEXMAT_BANK="$PWD/bad.bin" ./probe field-maple.tri 0 > bad-bank.log 2>&1; then exit 1; fi
