#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for angle in 25 35; do
    python3 geometry/generate.py "$angle" "geometry/ahmed-$angle.stl"
    surfaceCheck "geometry/ahmed-$angle.stl" > "results/surfaceCheck-$angle.log"
    grep -F 'Surface is closed' "results/surfaceCheck-$angle.log"
done
