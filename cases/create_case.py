"""Create a v2606 simpleFoam case from the project template."""
import argparse
from pathlib import Path
import math
import shutil

ROOT = Path(__file__).resolve().parents[1]
SPACING = {"coarse": 0.060, "medium": 0.050, "fine": 0.040}
LENGTH = 1.044
VELOCITY = 40.0
NU = 1.5e-5
INTENSITY = 0.003
VISCOSITY_RATIO = 10
K = 1.5 * (VELOCITY * INTENSITY) ** 2
OMEGA = K / (VISCOSITY_RATIO * NU)


def write(case, name, data, cls="dictionary", dimensions=None):
    path = case / name
    path.parent.mkdir(parents=True, exist_ok=True)
    header = f"FoamFile\n{{\n    format ascii;\n    class {cls};\n    object {path.name};\n}}\n"
    if dimensions:
        header += f"dimensions [{dimensions}];\n"
    path.write_text(header + data.strip() + "\n", newline="\n")


def make_case(angle, level, ranks, iterations):
    case = ROOT / "cases" / "runs" / f"{angle}-{level}"
    shutil.copytree(ROOT / "cases" / "template", case)
    surface = case / "constant" / "triSurface"
    surface.mkdir()
    shutil.copyfile(ROOT / f"geometry/ahmed-{angle}.stl", surface / "body.stl")
    h = SPACING[level]
    lo, hi = -2 * LENGTH, 6 * LENGTH
    nx, ny, nz = (round(size / h) for size in (hi - lo, 0.935, 1.4))
    write(case, "system/blockMeshDict", f"""
vertices
(
    ({lo} 0 0) ({hi} 0 0) ({hi} 0.935 0) ({lo} 0.935 0)
    ({lo} 0 1.4) ({hi} 0 1.4) ({hi} 0.935 1.4) ({lo} 0.935 1.4)
);
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary
(
    inlet {{ type patch; faces ((0 4 7 3)); }}
    outlet {{ type patch; faces ((1 2 6 5)); }}
    ground {{ type wall; faces ((0 3 2 1)); }}
    sky {{ type patch; faces ((4 5 6 7)); }}
    side {{ type patch; faces ((3 7 6 2)); }}
    symmetry {{ type symmetryPlane; faces ((0 1 5 4)); }}
);
""")
    slant_start = LENGTH - 0.222 * math.cos(math.radians(angle))
    write(case, "system/snappyHexMeshDict", f"""
castellatedMesh true;
snap true;
addLayers true;
geometry
{{
    body.stl {{ type triSurfaceMesh; name body; }}
    wake {{ type searchableBox; min (-0.18 -0.01 0); max (3.132 0.44 0.60); }}
    nearBody {{ type searchableBox; min (-0.07 -0.01 0); max (1.20 0.26 0.39); }}
    rear {{ type searchableBox; min ({slant_start - 0.03} -0.01 0.01); max (1.09 0.23 0.37); }}
}}
castellatedMeshControls
{{
    maxLocalCells 400000;
    maxGlobalCells 1200000;
    minRefinementCells 0;
    maxLoadUnbalance 0.10;
    nCellsBetweenLevels 3;
    features ({{ file "body.eMesh"; level 3; }});
    refinementSurfaces {{ body {{ level (3 3); patchInfo {{ type wall; }} }} }}
    resolveFeatureAngle 35;
    refinementRegions
    {{
        wake {{ mode inside; levels ((1 1)); }}
        nearBody {{ mode inside; levels ((1 2)); }}
        rear {{ mode inside; levels ((1 3)); }}
    }}
    locationInMesh (-1.05 0.36 0.62);
    allowFreeStandingZoneFaces true;
}}
snapControls
{{
    nSmoothPatch 5;
    tolerance 1.5;
    nSolveIter 80;
    nRelaxIter 8;
    nFeatureSnapIter 12;
    implicitFeatureSnap false;
    explicitFeatureSnap true;
    multiRegionFeatureSnap false;
}}
addLayersControls
{{
    relativeSizes false;
    layers {{ body {{ nSurfaceLayers 3; }} }}
    expansionRatio 1.25;
    firstLayerThickness 0.0010;
    minThickness 0.00030;
    nGrow 0;
    featureAngle 60;
    slipFeatureAngle 30;
    nRelaxIter 5;
    nSmoothSurfaceNormals 3;
    nSmoothNormals 5;
    nSmoothThickness 10;
    maxFaceThicknessRatio 0.5;
    maxThicknessToMedialRatio 0.35;
    minMedialAxisAngle 90;
    nBufferCellsNoExtrude 1;
    nLayerIter 50;
}}
meshQualityControls
{{
    #include "meshQualityDict"
    nSmoothScale 4;
    errorReduction 0.75;
}}
mergeTolerance 1e-6;
""")
    write(case, "system/decomposeParDict", f"numberOfSubdomains {ranks};\nmethod scotch;")
    write(case, "system/controlDict", f"""
application simpleFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {iterations};
deltaT 1;
writeControl timeStep;
writeInterval {250 if iterations % 250 == 0 else iterations};
purgeWrite 2;
writeFormat binary;
runTimeModifiable true;
functions
{{
    coefficients
    {{
        type forceCoeffs;
        libs (forces);
        patches (body);
        rho rhoInf;
        rhoInf 1;
        magUInf {VELOCITY};
        lRef {LENGTH};
        Aref 0.056;
        CofR (0.522 0 0.194);
        dragDir (1 0 0);
        liftDir (0 0 1);
        pitchAxis (0 1 0);
        executeControl timeStep;
        executeInterval 1;
        writeControl timeStep;
        writeInterval 1;
    }}
    wallYPlus
    {{
        type yPlus;
        libs (fieldFunctionObjects);
        executeControl writeTime;
        writeControl writeTime;
    }}
}}
""")
    fields = {
        "U": ("volVectorField", "0 1 -1 0 0 0 0", f"({VELOCITY} 0 0)",
              "fixedValue; value $internalField;", "inletOutlet; inletValue $internalField; value $internalField;", "noSlip;"),
        "p": ("volScalarField", "0 2 -2 0 0 0 0", "0",
              "zeroGradient;", "fixedValue; value uniform 0;", "zeroGradient;"),
        "k": ("volScalarField", "0 2 -2 0 0 0 0", str(K),
              "fixedValue; value $internalField;", "inletOutlet; inletValue $internalField; value $internalField;", "kqRWallFunction; value $internalField;"),
        "omega": ("volScalarField", "0 0 -1 0 0 0 0", str(OMEGA),
                  "fixedValue; value $internalField;", "inletOutlet; inletValue $internalField; value $internalField;", "omegaWallFunction; value $internalField;"),
        "nut": ("volScalarField", "0 2 -1 0 0 0 0", "0",
                "calculated; value uniform 0;", "calculated; value uniform 0;", "nutkWallFunction; value uniform 0;"),
    }
    for name, (cls, dimensions, value, inlet, outlet, wall) in fields.items():
        outer = "slip;" if name == "U" else "zeroGradient;"
        if name == "nut":
            outer = inlet
        write(case, f"0/{name}", f"""
internalField uniform {value};
boundaryField
{{
    #includeEtc "caseDicts/setConstraintTypes"
    inlet {{ type {inlet} }}
    outlet {{ type {outlet} }}
    ground {{ type {wall} }}
    body {{ type {wall} }}
    sky {{ type {outer} }}
    side {{ type {outer} }}
    symmetry {{ type symmetryPlane; }}
}}
""", cls, dimensions)
    print(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("angle", type=int, choices=(25, 35))
    parser.add_argument("level", choices=SPACING)
    parser.add_argument("--ranks", type=int, default=6)
    parser.add_argument("--iterations", type=int, default=1500)
    args = parser.parse_args()
    if args.ranks < 2 or args.iterations < 1:
        parser.error("Specify at least two ranks and one iteration")
    make_case(args.angle, args.level, args.ranks, args.iterations)
