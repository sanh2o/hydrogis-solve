# hydrogis-solve — Master index and summary

_Generated 2026-12-13T03:15:15Z by `hgs index`. Do not edit by hand._

## Summary

| Shelf | Count | Goes to |
|---|---|---|
| Open — physics format | 1 | Left to Solve (human-submitted packet) |
| Open — math format | 3 | Left to Solve (human-submitted packet) |
| Rediscovery atlas | 12 | own GitHub |
| Parked | 3 | own GitHub (watch list) |
| Benchmarks (local solve) | 1 | own GitHub |

Left to Solve duplicate index last synced: 2026-12-13T03:14:17Z

## Open candidates — Left to Solve physics format

| Id | Title | Format check | File |
|---|---|---|---|
| `ocn-square-lattice-critical-energy-constant` | Leading constant of the minimum energy of optimal channel networks on the square lattice at the critical exponent | ok | [catalogue/open/physics/ocn-square-lattice-critical-energy-constant.json](catalogue/open/physics/ocn-square-lattice-critical-energy-constant.json) |

## Open candidates — Left to Solve math-proposal format

| Id | Title | Format check | File |
|---|---|---|---|
| `map-label-rectangles-independent-set-ptas` | A PTAS for maximum independent set of axis-parallel rectangles (fixed-position map labelling) | ok | [catalogue/open/math/map-label-rectangles-independent-set-ptas.json](catalogue/open/math/map-label-rectangles-independent-set-ptas.json) |
| `nonconvex-polyhedral-terrain-geodesic-n-log-n` | Exact shortest paths on a non-convex polyhedral terrain in O(n log n) time | ok | [catalogue/open/math/nonconvex-polyhedral-terrain-geodesic-n-log-n.json](catalogue/open/math/nonconvex-polyhedral-terrain-geodesic-n-log-n.json) |
| `scheidegger-river-network-horton-tokunaga-ratios` | Horton and Tokunaga ratios of Scheidegger's random river network | ok | [catalogue/open/math/scheidegger-river-network-horton-tokunaga-ratios.json](catalogue/open/math/scheidegger-river-network-horton-tokunaga-ratios.json) |

## Rediscovery atlas (own GitHub; not for Left to Solve)

| Id | Title | Format check | File |
|---|---|---|---|
| `dem-depression-filling-priority-flood-rediscovered` | Priority-Flood depression filling was rediscovered several times within GIS | ok | [catalogue/atlas/dem-depression-filling-priority-flood-rediscovered.json](catalogue/atlas/dem-depression-filling-priority-flood-rediscovered.json) |
| `douglas-peucker-is-ramer` | Douglas-Peucker line simplification is Ramer's algorithm | ok | [catalogue/atlas/douglas-peucker-is-ramer.json](catalogue/atlas/douglas-peucker-is-ramer.json) |
| `green-ampt-solved-by-lambert-w` | Green-Ampt cumulative infiltration has a closed form in the Lambert W function | ok | [catalogue/atlas/green-ampt-solved-by-lambert-w.json](catalogue/atlas/green-ampt-solved-by-lambert-w.json) |
| `horton-bifurcation-ratio-four-is-random-tree-statistics` | Horton's bifurcation ratio near 4 is a property of random trees | ok | [catalogue/atlas/horton-bifurcation-ratio-four-is-random-tree-statistics.json](catalogue/atlas/horton-bifurcation-ratio-four-is-random-tree-statistics.json) |
| `kriging-is-gaussian-process-regression` | Kriging is Gaussian process regression | ok | [catalogue/atlas/kriging-is-gaussian-process-regression.json](catalogue/atlas/kriging-is-gaussian-process-regression.json) |
| `muskingum-cunge-is-diffusion-wave` | Muskingum-Cunge routing is a numerical diffusion-wave scheme | ok | [catalogue/atlas/muskingum-cunge-is-diffusion-wave.json](catalogue/atlas/muskingum-cunge-is-diffusion-wave.json) |
| `nash-cascade-is-gamma-distribution` | Nash's cascade of linear reservoirs gives the gamma density | ok | [catalogue/atlas/nash-cascade-is-gamma-distribution.json](catalogue/atlas/nash-cascade-is-gamma-distribution.json) |
| `scheidegger-network-is-coalescing-random-walks` | Scheidegger's river network is a system of coalescing random walks | ok | [catalogue/atlas/scheidegger-network-is-coalescing-random-walks.json](catalogue/atlas/scheidegger-network-is-coalescing-random-walks.json) |
| `strahler-order-is-ershov-register-number` | Horton-Strahler stream order equals the Ershov register number | ok | [catalogue/atlas/strahler-order-is-ershov-register-number.json](catalogue/atlas/strahler-order-is-ershov-register-number.json) |
| `theis-well-function-is-exponential-integral` | The Theis well function is the exponential integral E1 | ok | [catalogue/atlas/theis-well-function-is-exponential-integral.json](catalogue/atlas/theis-well-function-is-exponential-integral.json) |
| `thiessen-polygons-are-voronoi-cells` | Thiessen rainfall polygons are Voronoi cells | ok | [catalogue/atlas/thiessen-polygons-are-voronoi-cells.json](catalogue/atlas/thiessen-polygons-are-voronoi-cells.json) |
| `unit-hydrograph-is-lti-impulse-response` | The unit hydrograph is the impulse response of a linear time-invariant system | ok | [catalogue/atlas/unit-hydrograph-is-lti-impulse-response.json](catalogue/atlas/unit-hydrograph-is-lti-impulse-response.json) |

## Parked (real questions that fail the contract test)

| Id | Title | Why parked / twin | File |
|---|---|---|---|
| `hierarchical-branching-harris-path-correlations` | Correlation structure of the Harris path of the hierarchical branching process | stated as 'describe' rather than a yes/no question or a quantity; needs a sharper formulation first | [catalogue/parked/hierarchical-branching-harris-path-correlations.json](catalogue/parked/hierarchical-branching-harris-path-correlations.json) |
| `twenty-three-unsolved-problems-in-hydrology` | The 23 unsolved problems in hydrology (Bloschl et al. 2019) | science questions about real catchments; the settling evidence is observational, so nothing a sandbox or Lean can check. Useful as a crawl seed for sub-questions that are mathematical. | [catalogue/parked/twenty-three-unsolved-problems-in-hydrology.json](catalogue/parked/twenty-three-unsolved-problems-in-hydrology.json) |
| `watershed-random-landscape-sle-kappa` | Watersheds of uncorrelated random landscapes as SLE curves | no machine-checkable contract: a rigorous enclosure of kappa or of the fractal dimension 1.2168 is not reachable by a sandboxed computation, and a Lean proof is far beyond reach | [catalogue/parked/watershed-random-landscape-sle-kappa.json](catalogue/parked/watershed-random-landscape-sle-kappa.json) |

## Benchmarks

| Benchmark | Last verdict | Sandbox | Claimed interval |
|---|---|---|---|
| [ocn-grid-min-energy](catalogue/benchmarks/ocn-grid-min-energy/README.md) | reproducible | docker | ['1215124820749/50000000000', '24302496414987/1000000000000'] |

## Pipeline state

Documents crawled: 210. LLM spend to date: $1.01.

| Stage | Items |
|---|---|
| found | 2 |
| parked | 1 |
| rejected | 10 |
| reviewed | 7 |
