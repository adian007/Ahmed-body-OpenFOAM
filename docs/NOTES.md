# Dictionary guide

## Geometry and domain

The Python generator uses the OpenCASCADE kernel in Gmsh to round the nose and subtract a rear wedge. The wedge fixes the distance along the slant. The full watertight surface intersects the half-tunnel at its symmetry plane. The four support stilts are omitted. The center plane is located at y = 0 and the ground at z = 0.

## Mesh

- **blockMeshDict** defines the six faces of the tunnel and makes a nearly cubic background grid. Inlet and outlet distances are measured from the nose and tail, respectively.
- **surfaceFeatureExtractDict** identifies sharp STL edges. The rounded nose needs geometric surface resolution, while the slant and base also benefit from edge snapping.
- **snappyHexMeshDict** refines the background around the surface, follows the geometry, and adds prismatic layers. The near-body and rear boxes put more cells around the slant and base. A longer wake box resolves the downstream flow. The interior point tells OpenFOAM which side of the surface to retain. Absolute layer thickness keeps the wall-function target comparable when the background resolution changes.
- **meshQualityDict** supplies the installed tutorial's mesher limits. The independent checkMesh log records whether the resulting mesh passes.
- **decomposeParDict** selects Scotch to balance the cell workload across MPI ranks.

## Flow

- **transportProperties** sets the kinematic viscosity of an incompressible Newtonian fluid. Reynolds number is inlet speed times body length divided by kinematic viscosity.
- **turbulenceProperties** enables the k-omega SST RANS closure. Its near-wall behavior blends into a formulation designed for the outer flow. Steady RANS computes mean flow and can miss unsteady or asymmetric wake motion.
- **U** fixes the inlet velocity, uses stationary no-slip walls, and allows tangential flow along the top and side. The outlet's inletOutlet condition uses a prescribed velocity if flow locally reverses.
- **p** stores kinematic pressure. The outlet fixes the gauge pressure and the remaining outer boundaries use zero normal gradient or symmetry.
- **k** is turbulent kinetic energy per unit mass. For isotropic inlet fluctuations with fractional intensity I and mean velocity U, k = 3 (U I)^2 / 2.
- **omega** is specific dissipation rate. Using the nominal inlet relation nu_t = k / omega and viscosity ratio R = nu_t / nu gives omega = k / (R nu). SST's local limiter can change the resulting modeled eddy viscosity.
- **nut** stores modeled eddy viscosity. The wall function links the near-wall flow to the wall stress. A solved y+ value is a dimensionless first-cell distance based on wall shear, so layer thickness alone cannot guarantee the target range.
- **fvSchemes** selects steady time treatment, corrected diffusion and bounded second-order velocity advection. Turbulence transport uses bounded upwind as in the tutorial.
- **fvSolution** selects the linear solvers, the SIMPLE pressure-velocity coupling and relaxation. Its potentialFlow section controls potentialFoam initialization.
- **controlDict** selects simpleFoam and the write schedule. The forceCoeffs function object integrates pressure and shear on the body. It uses the half-model frontal area, streamwise drag, and vertical lift. The yPlus object reports near-wall resolution at field writes.

## Results

The input CSV records the numerical values used. The summary script computes a mean and sample standard deviation for the last 500 force samples. The drift test compares that mean drag with the preceding 500. A small drift can coexist with persistent oscillations. Coefficient history and mesh sensitivity remain separate checks.

The ParaView script reflects the half-model only for visualization. The full-looking wake and body therefore show the imposed symmetry. The pressure plot uses Cp = p / (U_inf^2 / 2), where OpenFOAM stores kinematic gauge pressure. The plotted colors interpolate the computed face values to points.
