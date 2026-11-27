#!/usr/bin/env bash
set -eu
printf 'WM_PROJECT_VERSION=%s\nWM_PROJECT_DIR=%s\nFOAM_TUTORIALS=%s\n' "$WM_PROJECT_VERSION" "$WM_PROJECT_DIR" "$FOAM_TUTORIALS"
dpkg-query -W openfoam2606
printf 'Available CPUs\n'
nproc
lscpu -e=CPU,CORE,SOCKET
printf 'Memory in GiB and MiB\n'
free -g
free -m
df -h / /mnt/d
for tool in simpleFoam potentialFoam paraview pvbatch pvpython gmsh python3 git ffmpeg; do
    if path=$(command -v "$tool"); then printf '%s %s\n' "$tool" "$path"; else printf '%s missing\n' "$tool"; fi
done
printf 'Tutorial %s\n' "$FOAM_TUTORIALS/incompressible/simpleFoam/motorBike"
