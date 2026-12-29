#!/bin/bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
R=$(mktemp -d /dev/shm/toad-native.XXXXXX);trap 'rm -rf "$R"' EXIT
g++ -std=c++17 -O2 -I/tmp/park-swarm-central/native -I/tmp/park-swarm-central/native/headers "$D/probe.cpp" -lz -pthread -o "$R/probe" >"$D/native-compile.log" 2>&1
blender -b -t 1 "$D/v2/EL-AMP-001-Bufo-bufo-adult.blend" -P "$D/export-native.py" -- "$R" >"$D/native-export.log" 2>&1
cp "$R/native-qa.json" "$D/"
python "$D/cook-native.py" "$R" "$D"
(cd "$R"; TEEF_TEXMAT=1 TEEF_TEXMAT_BANK="$R/native-bank.bin" ./probe "$R/native.tri.gz" 0 >"$D/native.log")
for m in on off;do sha256sum "$R/$m.ppm"|sed "s# $R/# #" >>"$D/native-raw.sha";convert "$R/$m.ppm" -resize 960x540 -quality 85 "$D/native-$m.jpg";done
