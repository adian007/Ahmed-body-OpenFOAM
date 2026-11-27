"""Plot 3D point clouds of speed deficit from the final medium-grid fields."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from paraview import servermanager
import paraview.simple as pv
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersCore import vtkProbeFilter

from render import open_case


def wake_points(case):
    source, time = open_case(case, ["internalMesh"])
    merged = pv.MergeBlocks(Input=source)
    merged.UpdatePipeline(time)
    x, y, z = np.meshgrid(
        np.linspace(0.015, 1.40, 96),
        np.linspace(-0.46, 0.46, 68),
        np.linspace(0.015, 0.58, 48),
        indexing="ij",
    )
    xyz = np.column_stack([axis.ravel() for axis in (x, y, z)])
    # Jitter the sampling lattice slightly to make depth easier to see.
    rng = np.random.default_rng(11)
    xyz += rng.uniform(-0.35, 0.35, xyz.shape) * [0.0146, 0.0137, 0.0120]
    xyz = xyz[rng.permutation(len(xyz))[:200000]]
    probe_xyz = xyz.copy()
    probe_xyz[:, 0] += 1.044
    probe_xyz[:, 1] = np.abs(probe_xyz[:, 1])
    points = vtkPoints()
    points.SetData(numpy_to_vtk(probe_xyz, deep=True))
    locations = vtkPolyData()
    locations.SetPoints(points)
    probe = vtkProbeFilter()
    probe.SetInputData(locations)
    probe.SetSourceData(servermanager.Fetch(merged))
    probe.Update()
    data = probe.GetOutput().GetPointData()
    speed = np.linalg.norm(vtk_to_numpy(data.GetArray("U")), axis=1)
    deficit = 40 - speed
    keep = (vtk_to_numpy(data.GetArray("vtkValidPointMask")) != 0) & (deficit >= 2)
    if not np.any(keep):
        raise RuntimeError(f"No wake samples found in {case}")
    return xyz[keep], deficit[keep]


def plot(cases, output):
    fig = plt.figure(figsize=(13.6, 6.0))
    axes = [fig.add_subplot(1, 2, index + 1, projection="3d") for index in range(2)]
    for angle, case, ax in zip((25, 35), cases, axes):
        xyz, deficit = wake_points(case)
        points = ax.scatter(
            *xyz.T, c=deficit, s=0.75, alpha=0.57, cmap="viridis",
            vmin=2, vmax=40, depthshade=False, linewidths=0, rasterized=True,
        )
        ax.set(
            title=f"{angle}° rear slant",
            xlabel="Distance behind base (m)", ylabel="Spanwise position (m)",
            zlabel="Height above ground (m)", xlim=(0, 1.4),
            ylim=(-0.46, 0.46), zlim=(0, 0.60),
            xticks=(0, 0.4, 0.8, 1.2), yticks=(-0.4, 0, 0.4),
            zticks=(0, 0.2, 0.4, 0.6),
        )
        ax.set_box_aspect((1.4, 0.92, 0.60))
        ax.view_init(elev=23, azim=-59)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_pane_color((0.98, 0.98, 0.98, 1))
    fig.subplots_adjust(left=0.025, right=0.88, bottom=0.055, top=0.90, wspace=0.25)
    fig.suptitle("Ahmed body wake · 3D speed deficit", fontsize=19)
    bar = fig.colorbar(points, cax=fig.add_axes([0.93, 0.23, 0.012, 0.53]))
    bar.solids.set_alpha(1)
    bar.set_label("Speed deficit relative to inlet (m/s)")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_25", type=Path)
    parser.add_argument("case_35", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--export-samples", action="store_true", help="Write samples to an NPZ file")
    args = parser.parse_args()
    cases = (args.case_25, args.case_35)
    if args.export_samples:
        arrays = {}
        for angle, case in zip((25, 35), cases):
            arrays[f"xyz_{angle}"], arrays[f"deficit_{angle}"] = wake_points(case)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(args.output, **arrays)
    else:
        plot(cases, args.output)
