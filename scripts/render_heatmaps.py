"""Render velocity on physical cross-flow planes for the two medium grids."""
import argparse
from pathlib import Path

import paraview.simple as pv

from render import color, configure, label, mirror, open_case, plane


def render_heatmap(case, angle, output):
    flow, time = open_case(case, ["internalMesh"])
    wall, _ = open_case(case, ["patch/body"])
    view = pv.CreateView("RenderView")
    view.ViewSize = [1920, 1080]
    view.ViewTime = time
    configure(view, [2.7, -3.7, 2.0], [1.06, 0, 0.24], [0, 0, 1], 0.65)
    body = pv.Show(mirror(wall), view)
    pv.ColorBy(body, None)
    body.DiffuseColor = [0.21, 0.25, 0.30]

    for index, offset in enumerate((0.080, 0.200, 0.450, 0.750)):
        x = 1.044 + offset
        section = mirror(plane(flow, [x, 0, 0], [1, 0, 0]))
        crop = pv.Clip(Input=section)
        crop.ClipType = "Box"
        crop.ClipType.Position = [x - 0.005, -0.43, 0]
        crop.ClipType.Length = [0.010, 0.86, 0.54]
        crop.Invert = 1
        crop.UpdatePipeline(time)
        if not crop.GetDataInformation().GetNumberOfCells():
            raise RuntimeError(f"No cells on the plane {offset} m behind the base")
        display = color(crop, view, "U", (0, 55), "Magnitude")
        display.Ambient = 1
        display.Diffuse = 0
        if index != 0:
            display.SetScalarBarVisibility(view, False)
    label(f"{angle} degree rear slant | Wake speed on four cross-flow planes", view)
    pv.SaveScreenshot(str(output), view, ImageResolution=[1920, 1080])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("angle", type=int, choices=(25, 35))
    parser.add_argument("case", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render_heatmap(args.case, args.angle, args.output)
