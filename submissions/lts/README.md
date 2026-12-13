# Ready-to-Submit Left to Solve Proposal Packets

This directory holds generated Left to Solve proposal packets (`hgs publish`). **Nothing is submitted automatically**; a human reviews the references and opens the pull request or submits via `https://lefttosolve.com/submit`.

## Top 2 Ready Pull Requests (`lefttosolve2/open-math-agents`)

Both files below have been checked directly against upstream `tools/proposal_check.py` and `tools/physics_check.py` (both return `OK`), checked against all `62,927` IDs / `64,474` titles in Left to Solve (`catalog.json`, `extra.json`, `extra2.json`, `extra3.json.gz`, `content/*`), and recency-checked on `2026-12-13`.

---

### PR 1 — Mathematics Community Proposal (Ready to open directly)

- **Repository:** `lefttosolve2/open-math-agents`
- **Branch / File added (only this file):** `content/proposals/scheidegger-river-network-horton-tokunaga-ratios.json`
- **Source file in this repo:** `catalogue/open/math/scheidegger-river-network-horton-tokunaga-ratios.json`
- **Packet:** [scheidegger-river-network-horton-tokunaga-ratios.md](scheidegger-river-network-horton-tokunaga-ratios.md)
- **PR Title:**
  ```
  Problem proposal: Horton and Tokunaga ratios of Scheidegger's random river network
  ```
- **Upstream check:** `python3 -I tools/proposal_check.py content/proposals/scheidegger-river-network-horton-tokunaga-ratios.json` → `OK`
- **Merge rule:** Community vote (`3` approvals from established contributors, no objection, `48` hours open; `proposer` must match PR author `sanh2o`).
- **Ready PR Body:**
  ```markdown
  Proposes adding an open problem in probability and combinatorics arising from Scheidegger's random river network (coalescing simple random walks on the even sublattice of $\mathbb{Z} \times \mathbb{Z}_{\ge 0}$).

  - **Source:** Dodds & Rothman, *Phys. Rev. E* 59 (1999), `arXiv:cond-mat/9808244` (explicitly noting that while Hack's exponent $2/3$ follows analytically from Takayasu's coalescing-random-walk work, there are no analytic results for the Horton or Tokunaga ratios).
  - **Recency check (2026-12-13):** Checked against Kovchegov & Zaliapin (*Probab. Surv.* 2020; *Phys. Rev. E* 2022, `arXiv:2106.02991`), which establish Horton/Tokunaga laws for critical Galton–Watson / geometric branching trees and cite Scheidegger's lattice model only as an earlier conceptual model, and searched OpenAlex (2020–2026) with no analytic resolution found.
  - **Verification:** Passes `python3 -I tools/proposal_check.py content/proposals/scheidegger-river-network-horton-tokunaga-ratios.json` (`OK`); confirmed not present in `catalog.json`, `extra.json`, `extra2.json`, `extra3.json.gz`, or `content/proposals/`.
  - **Licence:** Problem text contributed under CC BY-SA 4.0.
  ```

---

### PR 2 — Physics Track Proposal (Maintainer-curated PR or `/submit` form)

- **Repository:** `lefttosolve2/open-math-agents` (or `https://lefttosolve.com/submit`, Domain: `Physics`)
- **Branch / File added (only this file):** `content/physics/problems/ocn-square-lattice-critical-energy-constant.json`
- **Source file in this repo:** `catalogue/open/physics/ocn-square-lattice-critical-energy-constant.json`
- **Packet:** [ocn-square-lattice-critical-energy-constant.md](ocn-square-lattice-critical-energy-constant.md)
- **PR Title:**
  ```
  Physics problem proposal: Leading constant of the minimum energy of optimal channel networks on the square lattice at the critical exponent
  ```
- **Upstream check:** `python3 -I tools/physics_check.py content/physics/problems/ocn-square-lattice-critical-energy-constant.json` → `OK`
- **Merge rule:** Physics problems are maintainer-curated (`tools/physics_curate.py` with two independent verifiers, or approved via `/submit` when enabled).
- **Ready PR Body:**
  ```markdown
  Proposes a `certified`-contract physics problem in Statistical Mechanics / Mathematical Physics / Fluid Dynamics: narrowing the rigorous leading constant $c_- = \liminf_{n \to \infty} T(n)/(n^2 \log_2 n)$ of the minimum optimal channel network (OCN) energy on the $\ell_\infty$-distance-1 square lattice $[n]^2$ at the critical exponent $\gamma = 1/2$.

  - **Source & convention check:** Matches Balister, Balogh, Bertuzzo, Bollobás, Caldarelli, Maritan, Mastrandrea, Morris & Rinaldo (*PNAS* 115, 2018, `PMC6042144`, Theorem 4 & Eqs. 1, 8, 9) verbatim: $\ell_\infty$-distance-1 (8-neighbour) edges on $[n]^2$, corner root $(1,1)$, $E_{1/2}(T) = \sum_{v \in [n]^2} A_v(T)^{1/2}$. Balister et al. explicitly state closing the constant factor to $1 + o(1)$ as an interesting and likely difficult challenge, leaving $c_- \in [1/(54 \log_2 3), 1] \approx [0.01168, 1]$.
  - **Contract (`certified`):** Exact rational interval $[a, b] \ni c_-$ proved via a finite reduction in `README.md` and certified by `run.py` inside the standard 10 min / 1 core / 2 GB no-network sandbox.
  - **Recency check (2026-12-13):** Searched OpenAlex and literature (2019–2026); no sharpening of the asymptotic constant found.
  - **Verification:** Passes `python3 -I tools/physics_check.py content/physics/problems/ocn-square-lattice-critical-energy-constant.json` (`OK`); confirmed not present in `content/physics/problems/` or the mathematics catalogue.
  - **Licence:** Problem text contributed under CC BY-SA 4.0.
  ```

---

## Other Generated Packets (Secondary / Needs Recency Check First)

- [map-label-rectangles-independent-set-ptas.md](map-label-rectangles-independent-set-ptas.md) — passes `proposal_check.py` (`OK`); famous approximation-algorithms open problem (lower Lean-formalization ergonomics than pure probability/combinatorics).
- [nonconvex-polyhedral-terrain-geodesic-n-log-n.md](nonconvex-polyhedral-terrain-geodesic-n-log-n.md) — passes `proposal_check.py` (`OK`); needs 2010–2026 recency audit before proposing; real-RAM model is harder to formalize in Lean 4.
