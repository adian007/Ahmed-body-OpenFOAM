# Steady RANS study of the Ahmed body wake

## Method

The cases use the [recorded geometry and inlet conditions](../results/inputs.csv). The rear slant is varied across the wake transition while the frontal geometry, clearance, and tunnel boundaries are held fixed. The model omits the support stilts and imposes a stationary floor and a symmetry plane. The closure is k-omega SST with wall functions. The [dictionary guide](NOTES.md) records boundary conditions, numerical choices and inlet turbulence formulas.

## Mesh and iterative convergence

The [study table](../results/study.md) records the cases actually run. The accompanying [CSV](../results/study.csv) includes cells, mesh quality, y+ and force variability as those measurements become available. The [mesh uncertainty CSV](../results/mesh-uncertainty.csv) reports force differences and an exploratory grid convergence index when the three drag means pass the drift criterion and admit a positive-order monotonic Richardson fit. It uses global cell count as a characteristic spacing for locally refined meshes. [Celik et al.](https://doi.org/10.1115/1.2960953) A drag mean is treated as meeting the iterative criterion only when two consecutive force windows satisfy the specified tolerance.

The completed coarse grid passed checkMesh with 192,533 cells. The body had a mean y+ of 60.00377, with a local range of 4.730559 to 178.2985. The mean falls in the intended wall-function range, while local values extend on both sides. The final drag and lift means were 0.28733515 and 0.3252956. See the [logged mesh and force statistics](../results/study.csv).

Mean drag decreased from the coarse grid through the medium and fine grids. The medium-to-fine change was -0.00438046 in Cd. The fine-grid convergence index is 2.40%, based on an apparent order of 3.10. The refinement ratios are close to unity, and cell counts describe only a global resolution scale. Treat the estimate as an indication of mesh sensitivity. The fine solution retained small force oscillations, with a final-window drag standard deviation of 0.000653606 and a window-to-window drift of 0.0079964%. [Mesh uncertainty CSV](../results/mesh-uncertainty.csv) · [Force and mesh measurements](../results/study.csv)

## Validation and limitations

The [reference CSV](../results/references.csv) records the experimental values and Reynolds numbers used for comparison. The original Ahmed value has a different Reynolds number from this simulation. The later Meile data are closer in Reynolds number, but their wind tunnel and floor boundary-layer development differ from this domain. The higher-angle coefficients were read from the experimental bars in Meile et al. Figure 4b. Its lift is near zero, so percentage differences in lift can be large even for a small absolute difference.

Steady RANS may misrepresent partial separation and reattachment on the shallower slant, which can shift the predicted surface pressures, vortex strength, and drag. A collaborative comparison of higher-fidelity models documents the difficulty of reproducing both wake regimes. [Serre et al.](https://www.sciencedirect.com/science/article/pii/S0167610511001885) The enforced symmetry also excludes asymmetric wake modes. Evaluate these limitations alongside measured mesh sensitivity and force drift before attributing any discrepancy to the turbulence model.

The explicitly requested original Ahmed drag benchmark is recorded as supplied. Meile et al. reproduce a slightly different original-data value in Figure 3. The Reynolds-matched comparison uses the printed experimental labels in Figure 4.
