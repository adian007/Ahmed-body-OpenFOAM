"""Render Ahmed case outputs with ParaView's OpenFOAM reader."""
import argparse
import math
from pathlib import Path

import paraview.simple as pv

pv._DisableFirstRenderCameraReset()


def open_case(filename, regions):
    source = pv.OpenFOAMReader(FileName=str(filename.resolve()))
    source.MeshRegions = regions
    source.CellArrays = ["U", "p"]
    source.Createcelltopointfiltereddata = int("internalMesh" in regions)
    source.UpdatePipelineInformation()
    time = source.TimestepValues[-1]
    source.UpdatePipeline(time)
    fixed = pv.ForceTime(Input=source)
    fixed.ForcedTime = time
    fixed.IgnorePipelineTime = 1
    fixed.UpdatePipeline()
    return fixed, time


def configure(view, position, focus, up, scale):
    view.CameraPosition = position
    view.CameraFocalPoint = focus
    view.CameraViewUp = up
    view.CameraParallelProjection = 1
    view.CameraParallelScale = scale
    view.GetActiveCamera().SetClippingRange(0.01, 100)
    view.Background = [0.96, 0.97, 0.99]
    view.UseColorPaletteForBackground = 0
    view.OrientationAxesVisibility = 0


def color(source, view, array, limits, component=""):
    display = pv.Show(source, view)
    field = ("POINTS", array, component) if component else ("POINTS", array)
    pv.ColorBy(display, field, separate=True)
    lookup = pv.GetColorTransferFunction(array, display, separate=True)
    lookup.RescaleTransferFunction(*limits)
    lookup.ApplyPreset("Cool to Warm (Extended)", True)
    display.SetScalarBarVisibility(view, True)
    bar = pv.GetScalarBar(lookup, view)
    bar.Title = "Speed (m/s)" if array == "U" else array
    bar.ComponentTitle = ""
    bar.Orientation = "Horizontal"
    bar.WindowLocation = "Lower Right Corner"
    bar.ScalarBarLength = 0.24
    bar.TitleFontSize = 17
    bar.LabelFontSize = 15
    bar.AutomaticLabelFormat = 0
    bar.LabelFormat = "%.0f" if array == "U" else "%.2f"
    bar.RangeLabelFormat = bar.LabelFormat
    if hasattr(bar, "TitleColor"):
        bar.TitleColor = bar.LabelColor = [0.1, 0.15, 0.22]
    return display


def plane(source, origin, normal):
    cut = pv.Slice(Input=source)
    cut.SliceType = "Plane"
    cut.SliceType.Origin = origin
    cut.SliceType.Normal = normal
    return cut


def mirror(source):
    reflected = pv.Reflect(Input=source)
    reflected.PlaneMode = "Interactive"
    reflected.ReflectionPlane.Origin = [0, 0, 0]
    reflected.ReflectionPlane.Normal = [0, 1, 0]
    reflected.CopyInput = 1
    reflected.ReflectAllInputArrays = 1
    return reflected


def label(title, view):
    text = pv.Text()
    text.Text = title
    display = pv.Show(text, view)
    display.WindowLocation = "Upper Left Corner"
    display.Color = [0.1, 0.15, 0.22]
    display.FontSize = 25
    return text


def render(case, out, q_value, frames):
    volume, time = open_case(case, ["internalMesh"])
    half_wall, _ = open_case(case, ["patch/body"])
    wall = mirror(half_wall)
    view = pv.CreateView("RenderView")
    view.ViewSize = [1920, 1080]
    view.ViewTime = time
    wake_camera = ([3.2, 2.8, 1.8], [1.15, 0.13, 0.23], [0, 0, 1], 0.71)

    def save(filename):
        pv.SaveScreenshot(str(out / (filename + ".png")), view, ImageResolution=[1920, 1080])

    def body():
        display = pv.Show(wall, view)
        pv.ColorBy(display, None)
        display.DiffuseColor = [0.28, 0.32, 0.39]

    def clear(*sources):
        for source in sources:
            display = pv.GetDisplayProperties(source, view)
            if getattr(display, "LookupTable", None) is not None:
                display.SetScalarBarVisibility(view, False)
            pv.Hide(source, view)

    stream = pv.StreamTracer(Input=volume, SeedType="Line")
    stream.SeedType.Point1 = [-0.45, 0.015, 0.055]
    stream.SeedType.Point2 = [-0.45, 0.39, 0.45]
    stream.SeedType.Resolution = 28
    stream.Vectors = ["POINTS", "U"]
    stream.MaximumStreamlineLength = 2.9
    configure(view, *wake_camera)
    body()
    stream = mirror(stream)
    color(stream, view, "U", (0, 55), "Magnitude")
    title = label("Streamlines", view)
    save("streamlines")
    clear(stream, title)

    grad = pv.Gradient(Input=volume)
    grad.ScalarArray = ["POINTS", "U"]
    grad.ComputeQCriterion = 1
    iso = pv.Contour(Input=grad)
    iso.ContourBy = ["POINTS", "Q Criterion"]
    iso.Isosurfaces = [q_value]
    iso = mirror(iso)
    color(iso, view, "U", (0, 55), "Magnitude")
    title = label(f"Q = {q_value:g} s^-2", view)
    save("q-criterion")
    if frames:
        animation = out / "frames"
        animation.mkdir(exist_ok=True)
        for i in range(frames):
            turn = math.radians(35) + math.tau * i / frames
            xyz = [1.15 + 3.1 * math.cos(turn), 0.13 + 3.1 * math.sin(turn), 1.45]
            configure(view, xyz, [1.15, 0.13, 0.23], [0, 0, 1], 0.71)
            pv.SaveScreenshot(str(animation / f"{i:04d}.png"), view, ImageResolution=[1920, 1080])
    clear(iso, title, wall)

    cp = pv.Calculator(Input=pv.MergeBlocks(Input=wall))
    cp.ResultArrayName = "Cp"
    cp.AttributeType = "Cell Data"
    cp.Function = "p / 800"
    point_cp = pv.CellDatatoPointData(Input=cp)
    point_cp.UpdatePipeline(time)
    configure(view, [3.2, 2.8, 1.8], [0.53, 0, 0.20], [0, 0, 1], 0.42)
    pressure_display = color(point_cp, view, "Cp", (-2, 1.05))
    pressure_display.Ambient = 0.8
    pressure_display.Diffuse = 0.2
    title = label("Surface pressure coefficient", view)
    save("pressure")
    clear(point_cp, title)

    center = plane(volume, [0, 1e-7, 0], [0, 1, 0])
    configure(view, [1.0, -6, 0.42], [1.0, 0, 0.42], [0, 0, 1], 0.82)
    display = color(center, view, "U", (0, 55), "Magnitude")
    title = label("Symmetry plane", view)
    save("symmetry-speed")
    display.Representation = "Surface With Edges"
    save("symmetry-mesh")
    clear(center, title)

    for mm in (80, 200):
        x = 1.044 + mm / 1000
        cut = mirror(plane(volume, [x, 0, 0], [1, 0, 0]))
        configure(view, [x + 6, 0, 0.30], [x, 0, 0.30], [0, 0, 1], 0.43)
        color(cut, view, "U", (0, 55), "Magnitude")
        title = label(f"{mm} mm downstream", view)
        save(f"cross-flow-{mm}mm")
        clear(cut, title)


def compare(first, second, out):
    layout = pv.CreateLayout()
    layout.SplitHorizontal(0, 0.5)
    for location, filename, angle in ((1, first, 25), (2, second, 35)):
        source, time = open_case(filename, ["internalMesh"])
        view = pv.CreateView("RenderView")
        pv.AssignViewToLayout(view=view, layout=layout, hint=location)
        view.ViewTime = time
        cut = plane(source, [0, 1e-7, 0], [0, 1, 0])
        cut.UpdatePipeline()
        configure(view, [1.19, -6, 0.39], [1.19, 0, 0.39], [0, 0, 1], 0.88)
        color(cut, view, "U", (0, 55), "Magnitude")
        label(f"{angle} degree rear slant", view)
    layout.SetSize(1920, 1080)
    pv.SaveScreenshot(str(out / "wake-comparison.png"), layout, ImageResolution=[1920, 1080])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--q", type=float, default=2500)
    parser.add_argument("--frames", type=int, default=0)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.compare:
        compare(args.case, args.compare, args.output)
    else:
        render(args.case, args.output, args.q, args.frames)
