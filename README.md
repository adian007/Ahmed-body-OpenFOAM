# Ahmed body CFD in OpenFOAM

This project compares the wakes of two rear slant angles using steady incompressible RANS. The study uses the OpenCFD build recorded in [the environment log](results/environment.log). The [input CSV](results/inputs.csv) records the geometry and flow conditions. Both parametric surfaces passed OpenFOAM's closure check.


![Velocity-colored Q criterion isosurface from the completed coarse case](results/25-coarse/figures/q-criterion.png)

*Coarse Ahmed wake. ParaView reflects the simulated half-model around its symmetry plane.*

## Results

| Rear slant | Mesh | Cells | Mean Cd | Mean Cl | Status |
| --- | --- | ---: | ---: | ---: | --- |
| 25 degrees | Coarse | 192,533 | 0.28733515 | 0.3252956 | Cd criterion met |
| 25 degrees | Medium | 317,112 | 0.280797596 | 0.3131310182 | Cd criterion met |
| 25 degrees | Fine | 567,609 | 0.2764171382 | 0.3143828804 | Cd criterion met |
| 35 degrees | Medium | 317,436 | 0.2902756648 | 0.037569360214874 | Cd criterion met |

The [study CSV](results/study.csv) includes force variability, mesh quality, y+, and differences from the experimental references.

At matched medium resolution the simulation predicts an increase in drag with rear slant angle. The Reynolds-matched wind tunnel data show a decrease. The [report](docs/report.md) discusses the force oscillations, mesh sensitivity, and validation limits.

![Comparison of symmetry-plane velocity at matched medium resolution](results/figures/wake-comparison.png)

[Drag history](results/figures/cd-history.png) · [Mesh convergence](results/figures/mesh-convergence.png) · [Orbit frames](results/25-coarse/figures/frames)

## Reproduce

Start the versioned environment from a WSL shell and change to this repository.

```bash
openfoam2606
cd /path/to/ahmed-body-openfoam
bash scripts/check-environment.sh
bash scripts/verify-motorbike.sh
bash scripts/generate-geometry.sh
bash scripts/Allrun 25 coarse
bash scripts/Allrun 25 medium
bash scripts/Allrun 25 fine
bash scripts/Allrun 35 medium
python3 scripts/summarize.py
```

Run each case in sequence to limit RAM use. The optional third argument to Allrun is mesh or solve to run those stages separately. Use post to retry field reconstruction after a completed solve. RANKS and ITERATIONS override the defaults when constructing a new case. Generated case directories are excluded from Git. The [study table](results/study.md) and [CSV](results/study.csv) retain separate statuses for pending cases, mesh checks, and the drag convergence criterion. Experimental benchmarks are tracked in [references.csv](results/references.csv).

## Post-processing

After a solved case reconstructs its latest fields, run:

```bash
python3 scripts/summarize.py
python3 scripts/plot.py
pvbatch --force-offscreen-rendering scripts/render.py cases/runs/25-coarse/25-coarse.foam results/25-coarse/figures --frames 90
pvbatch --force-offscreen-rendering scripts/render.py cases/runs/25-medium/25-medium.foam results/25-medium/figures
pvbatch --force-offscreen-rendering scripts/render.py cases/runs/35-medium/35-medium.foam results/35-medium/figures
pvbatch --force-offscreen-rendering scripts/render.py cases/runs/25-medium/25-medium.foam results/figures --compare cases/runs/35-medium/35-medium.foam
```

Matplotlib is required for the plots. Run ParaView in an environment with working offscreen OpenGL, or open the matching case with ParaView's pvpython from a desktop session. If ffmpeg is available, encode the render frames with:

```bash
ffmpeg -framerate 30 -i results/25-coarse/figures/frames/%04d.png -c:v libx264 -pix_fmt yuv420p results/25-coarse/figures/orbit.mp4
```

## 3D wake heatmaps

[25-degree case](results/figures/heatmap-3d-25.png) · [35-degree case](results/figures/heatmap-3d-35.png)

Each image shows flow speed on cross-flow planes 80, 200, 450, and 750 mm downstream of the body base. Both medium cases use the same camera and 0–55 m/s color scale. After reconstruction, run the heatmap script with pvbatch:

```bash
pvbatch --force-offscreen-rendering scripts/render_heatmaps.py 25 cases/runs/25-medium/25-medium.foam results/figures/heatmap-3d-25.png
pvbatch --force-offscreen-rendering scripts/render_heatmaps.py 35 cases/runs/35-medium/35-medium.foam results/figures/heatmap-3d-35.png
```

### 3D wake point clouds

[Point-cloud comparison](results/figures/wake-cloud-3d.png) uses the same sampling positions for the final fields of both medium cases. Points show where the flow is at least 2 m/s slower than the inlet. The color scale shows the speed deficit. The sampled half-domain is reflected across the centre plane.
