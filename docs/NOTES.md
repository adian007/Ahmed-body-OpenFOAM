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

## How to read the numerical settings

### Mesh construction

The background grid rounds each tunnel dimension divided by the nominal background spacing to the nearest cell count. The simpleGrading values are all one, so cells stay uniform along each block direction. The grid is only approximately cubic because each dimension is divided into a whole number of cells. The coarse, medium and fine cases vary the nominal spacing while keeping the same refinement recipe.

A refinement level halves the cell edge length in each direction relative to the preceding level. The wake box requests level 1, the near-body box level 2, and the rear box, sharp edges and STL surface level 3. The box's longest dimension extends the finer wake resolution two body lengths downstream. Three transition cells between levels ease the jump in cell size. The local and global cell caps bound refinement requests, and the load-imbalance threshold tells snappyHexMesh when to redistribute work across ranks. The solution point is in the upstream tunnel air, outside the solid. The STL appears as a wall patch, while the boxes guide refinement and have no boundary conditions of their own.

Surface feature extraction uses an included-angle cutoff to pick out the sharp slant and base edges. Explicit feature snapping attracts the mesh to those extracted edges. The attraction tolerance is relative to local edge length. Patch smoothing, displacement smoothing and relaxation help the surface move without folding cells. Feature snapping is iterated separately. The mesh merge tolerance limits how close points must be before snappyHexMesh treats them as equivalent.

Layer extrusion requests three cells of starting thickness 1 mm and a geometric expansion ratio of 1.25. Thickness is absolute so the intended first-cell height is comparable across mesh levels. The minimum thickness, face-to-thickness limit and medial-axis limit prevent extrusion through narrow or distorted regions. The feature and slip angles control extrusion at sharp corners and adjoining patches. Smoothing settings limit abrupt changes in normals and thickness. The buffer cell softens the transition where extrusion stops. The iteration caps limit the number of smoothing and layer attempts. Mesher reports give actual layer coverage, which can fall short of the request.

The tutorial's mesh-quality include supplies limits for volume, non-orthogonality, skewness, concavity and related cell checks. The minimum face weight avoids interpolation almost entirely from one cell across a face. The mesher can reduce displacements where a quality limit is violated. A separate checkMesh run verifies the written mesh before initialization.

### Solver and force history

All fields have explicit dimensions. The shared v2606 constraint include supplies processor boundary types when the initial fields are copied to the mesh partitions. The inlet turbulence values are set by the formulas above. Pressure has arbitrary gauge zero at the outlet. The prescribed velocity at a locally reversing outlet is the freestream value specified in the case. The walls set velocity to zero, while their turbulent quantities use the corresponding SST wall functions. The symmetry plane sets normal flow to zero and mirrors scalar gradients.

The steady-state time scheme removes the physical time derivative. A SIMPLE iteration advances the numerical equations toward a steady solution. Linear face interpolation estimates values between neighboring cells. The limited Gauss velocity gradient can reduce extrapolation near sharp variations, and linearUpwindV uses that gradient to provide second-order velocity advection where the limiter permits it. Bounded upwind for k and omega prioritizes stability and positive turbulence fields. Corrected normal gradients and diffusion account for non-orthogonal cells. The meshWave method computes distance to the walls for the turbulence model.

GAMG accelerates the pressure solution by correcting errors on multiple grid scales. The pressure and velocity-potential equations share its settings. Velocity and turbulence use Gauss-Seidel smoothing. Relative tolerances allow a linear solve to stop after sufficient residual reduction within an outer iteration. Absolute tolerances bound the target residual as each equation settles. Consistent SIMPLE follows the base tutorial's pressure-velocity coupling, with its relaxation factors to damp outer-iteration updates. The potential-flow solve takes extra non-orthogonal corrections to establish a useful starting flux before the RANS iterations.

The control dictionary treats each iteration as a unit step, writes binary fields at checkpoints, and retains the two latest field times to reduce storage. The case generator ensures the final configured iteration is a field checkpoint. For restart recovery, the reader selects the latest saved time. The force integral excludes the ground and tunnel patches and normalizes by the half-area and inlet dynamic pressure. The reference length and moment origin affect moments. Drag and lift depend on their given directions and reference area. The equivalent full model doubles the force and area, leaving the coefficients unchanged.

The yPlus function writes patch minimum, maximum and mean values at field checkpoints. The results table takes the final body row. Mesh-quality measurements, wall resolution and force stability address different parts of numerical verification.
