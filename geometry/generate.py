"""Generate a closed Ahmed body STL with Gmsh's OpenCASCADE kernel."""
import argparse
import math
from pathlib import Path
import re
import subprocess
import tempfile


def generate(angle, output):
    length, width, height = 1.044, 0.389, 0.288
    clearance, radius, slant = 0.050, 0.100, 0.222
    radians = math.radians(angle)
    roof = clearance + height
    y = -width / 2
    start = length - slant * math.cos(radians)
    end_z = roof - slant * math.sin(radians)

    # Extend the triangular cutter outside the solid to avoid coincident faces.
    cutter_x = length + 0.1
    cutter_z = end_z - (cutter_x - length) * math.tan(radians)
    cutter_top_x = start - 0.1
    cutter_top_z = roof + 0.1 * math.tan(radians)
    source = f"""
SetFactory("OpenCASCADE");
Box(1) = {{0, {y}, {clearance}, {length}, {width}, {height}}};
eps = 1e-6;
front() = Curve In BoundingBox {{-eps, {y}-eps, {clearance}-eps,
                                 eps, {-y}+eps, {roof}+eps}};
If (#front() != 4)
  Error("Expected four front edges");
EndIf
nose() = Fillet {{1}} {{front()}} {{{radius}}};
Point(101) = {{{cutter_top_x}, {y-0.1}, {cutter_top_z}}};
Point(102) = {{{cutter_x}, {y-0.1}, {cutter_z}}};
Point(103) = {{{cutter_x}, {y-0.1}, {roof+0.1}}};
Point(104) = {{{cutter_top_x}, {y-0.1}, {roof+0.1}}};
Line(101) = {{101, 102}};
Line(102) = {{102, 103}};
Line(103) = {{103, 104}};
Line(104) = {{104, 101}};
Curve Loop(101) = {{101, 102, 103, 104}};
Plane Surface(101) = {{101}};
cutter() = Extrude {{0, {width+0.2}, 0}} {{ Surface{{101}}; }};
body() = BooleanDifference {{ Volume{{nose()}}; Delete; }}
                          {{ Volume{{cutter(1)}}; Delete; }};
Physical Surface("body") = Boundary {{ Volume{{body()}}; }};
Mesh.MeshSizeMin = 0.003;
Mesh.MeshSizeMax = 0.006;
Mesh.StlOneSolidPerSurface = 0;
"""
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        model = Path(directory) / "body.geo"
        stl = Path(directory) / "body.stl"
        model.write_text(source)
        result = subprocess.run(
            ["gmsh", str(model), "-2", "-format", "stl", "-o", str(stl)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode or re.search(r"^Error\s*:", result.stderr, re.MULTILINE):
            raise RuntimeError(result.stdout + result.stderr)
        mesh = stl.read_text().splitlines()
        if len(mesh) < 10 or not mesh[-1].startswith("endsolid"):
            raise RuntimeError("Gmsh did not produce an ASCII STL surface")
        mesh[0], mesh[-1] = "solid body", "endsolid body"
        output.write_text("\n".join(mesh) + "\n", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("angle", type=int, choices=(25, 35))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    generate(args.angle, args.output)
