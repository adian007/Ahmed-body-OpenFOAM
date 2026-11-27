# Steady RANS study of the Ahmed body wake

## Method

The cases use the [recorded geometry and inlet conditions](../results/inputs.csv). The rear slant is varied across the wake transition while the frontal geometry, clearance, and tunnel boundaries are held fixed. The model omits the support stilts and imposes a stationary floor and a symmetry plane. The closure is k-omega SST with wall functions. The [dictionary guide](NOTES.md) records boundary conditions, numerical choices and inlet turbulence formulas.

## Mesh and iterative convergence

The [study table](../results/study.md) records the cases actually run. The accompanying [CSV](../results/study.csv) includes cells, mesh quality, y+ and force variability as those measurements become available. A mesh-resolution assessment requires the three valid meshes at the lower slant. A drag mean is treated as meeting the iterative criterion only when two consecutive force windows satisfy the specified tolerance.

## Validation and limitations

The [reference CSV](../results/references.csv) records the experimental values and Reynolds numbers used for comparison. The original Ahmed value has a different Reynolds number from this simulation. The later Meile data are closer in Reynolds number, but their wind tunnel and floor boundary-layer development differ from this domain. Figure 4b in Meile et al. is the primary source for the higher angle. Its experimental coefficient remains a TODO until verified.

Steady RANS may misrepresent partial separation and reattachment on the shallower slant, which can shift the predicted surface pressures, vortex strength, and drag. The enforced symmetry also excludes asymmetric wake modes. Evaluate these limitations alongside measured mesh sensitivity and force drift before attributing any discrepancy to the turbulence model.
