# Benchmark: minimum OCN energy on the n × n grid (γ = 1/2, corner outlet)

**Shelf:** benchmark (own GitHub). Not proposed to Left to Solve: finite-n optima are a computation we set up
ourselves. Nobody has stated them as an open problem. They feed the open candidate
`open/physics/ocn-square-lattice-critical-energy-constant` with data, and they act as the pipeline's end-to-end test of
the "solve locally → certified interval → publish" path.

| Item | Value |
|---|---|
| Quantity | T(n) = min over 4-neighbour ($\ell_1$) drainage trees of $\sum_{v\ne \text{outlet}} \sqrt{A(v)}$ (definition in `run.py` docstring; note that the Left to Solve asymptotic candidate `ocn-square-lattice-critical-energy-constant` follows Balister et al.'s 8-neighbour $\ell_\infty$ grid convention) |
| Method, n ≤ 4 | Enumerate every spanning tree; the count is checked against Kirchhoff's matrix-tree theorem |
| Method, n ≥ 5 | Simulated annealing gives a real tree, so a valid upper end; lower end is the trivial n² − 1 |
| Rigour | No floating-point √ in the result: each √k is bracketed by integer square roots at scale 10¹² |
| Claim | `claim.json` holds the exact enclosure of T(4) |
| Limits | Python stdlib only, one core, < 2 s for n = 4, far inside 10 min / 2 GB |

## Results so far

| n | Trees enumerated | T(n) enclosure (≈) | Status |
|---|---|---|---|
| 2 | 4 | 3.414213562373 | exact |
| 3 | 192 | 11.277916867529 | exact |
| 4 | 100,352 | 24.302496414980 – 24.302496414987 | exact |
| 5+ | — | upper bound only | needs branch-and-bound or an ILP lower bound (next step) |

## Next step (for the VPS)
Exact values for n = 5–8 need a real lower bound. The candidate methods are a branch-and-bound over parent
assignments with a flow relaxation, or a mixed-integer formulation with √ piecewise-linear under-estimators. Only
results that come with a certified lower end count as `exact`.
