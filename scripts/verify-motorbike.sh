#!/usr/bin/env bash
set -eu
out=$(cd "$(dirname "$0")/../results" && pwd)
work=$(mktemp -d /tmp/ahmed-motorbike.XXXXXXXX)
cp -a "$FOAM_TUTORIALS/incompressible/simpleFoam/motorBike/." "$work/"
cd "$work"
echo "$work" | tee "$out/motorBike-workdir.log"
status=0
timeout 110m bash ./Allrun > "$out/motorBike-Allrun.log" 2>&1 || status=$?
for log in log.*; do
    if [ -f "$log" ]; then cp "$log" "$out/motorBike-$log"; fi
done
test "$status" -eq 0
grep -q '^End' log.simpleFoam
grep -E 'Mesh OK|Failed [0-9]+ mesh checks' log.checkMesh
