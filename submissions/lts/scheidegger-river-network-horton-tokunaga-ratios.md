# Left to Solve proposal packet: scheidegger-river-network-horton-tokunaga-ratios

Status: READY FOR HUMAN REVIEW. Nothing has been sent. Read it, check the references, then either paste the fields
into https://lefttosolve.com/submit or open the PR yourself. Domain on the form: Mathematics.

## Pull request details (`lefttosolve2/open-math-agents`)
- **Channel:** Math community proposal PR (3 established-contributor approvals, no objection, 48h)
- **Target file:** `content/proposals/scheidegger-river-network-horton-tokunaga-ratios.json`
- **PR title:** `Problem proposal: Horton and Tokunaga ratios of Scheidegger's random river network`
- **Proposer (must match PR author):** `sanh2o`
- **Upstream validator:** `python3 -I tools/proposal_check.py content/proposals/scheidegger-river-network-horton-tokunaga-ratios.json`

## Ready JSON (`content/proposals/scheidegger-river-network-horton-tokunaga-ratios.json`)
```json
{
  "id": "scheidegger-river-network-horton-tokunaga-ratios",
  "title": "Horton and Tokunaga ratios of Scheidegger's random river network",
  "statement": "Scheidegger's model: on the lattice $L=\\{(x,t)\\in\\mathbb Z\\times\\mathbb Z_{\\ge0}: x+t \\text{ even}\\}$ each site $(x,t)$ with $t\\ge1$ drains to $(x-1,t-1)$ or $(x+1,t-1)$ with probability $1/2$ each, independently. Equivalently the drainage paths are coalescing simple random walks run downward. The sites draining into $(0,0)$ form a random rooted tree in which every vertex has at most two upstream neighbours. Give it Horton-Strahler orders (leaves have order 1; a vertex whose two upstream branches have equal order $k$ gets order $k+1$, otherwise it keeps the larger order), and let $N_k$ be the number of streams (maximal paths of constant order) of order $k$ in the basin truncated at height $t\\le H$.\n\n**Question.** As $H\\to\\infty$, does the strong Horton law hold, i.e. does $\\mathbb E N_k/\\mathbb E N_{k+1}$ converge to a constant $R_B$ for each fixed large $k$ (in the sense of Kovchegov and Zaliapin), is the network Tokunaga self-similar with $T_{k}=a\\,c^{k-1}$, and what are the exact values of $R_B$, $a$ and $c$? Simulations give $R_B\\approx5.2$ and a length ratio $\\approx3.0$.",
  "why_open": "Dodds and Rothman (Phys. Rev. E 59, 1999, arXiv cond-mat/9808244) note that while the Scheidegger model's scaling exponents (Hack exponent $2/3$, among others) are known exactly through Takayasu's work on coalescing random walks, there are no analytic results for the Tokunaga ratio $T_1$ or the Horton ratios, which they measure only by simulation. Kovchegov and Zaliapin's theory of random self-similar trees (Probability Surveys 2020; Phys. Rev. E 2022, arXiv 2106.02991) establishes Horton and Tokunaga laws for critical Galton-Watson and geometric branching processes, citing Scheidegger's lattice model only as an earlier conceptual model without deriving its Horton or Tokunaga constants. An OpenAlex and literature check on 2026-12-13 found no 2020-2026 analytic proof of $R_B$, $a$, or $c$ for Scheidegger's coalescing-random-walk tree.",
  "references": [
    "https://arxiv.org/abs/cond-mat/9808244",
    "https://doi.org/10.1214/19-PS331",
    "https://arxiv.org/abs/2106.02991",
    "https://arxiv.org/abs/math/0311254"
  ],
  "fields": [
    "Probability",
    "Combinatorics"
  ],
  "authors": [
    "Peter Sheridan Dodds",
    "Daniel H. Rothman"
  ],
  "year": 1999,
  "proposer": "sanh2o"
}
```

## Title
Horton and Tokunaga ratios of Scheidegger's random river network

## Statement
Scheidegger's model: on the lattice $L=\{(x,t)\in\mathbb Z\times\mathbb Z_{\ge0}: x+t \text{ even}\}$ each site $(x,t)$ with $t\ge1$ drains to $(x-1,t-1)$ or $(x+1,t-1)$ with probability $1/2$ each, independently. Equivalently the drainage paths are coalescing simple random walks run downward. The sites draining into $(0,0)$ form a random rooted tree in which every vertex has at most two upstream neighbours. Give it Horton-Strahler orders (leaves have order 1; a vertex whose two upstream branches have equal order $k$ gets order $k+1$, otherwise it keeps the larger order), and let $N_k$ be the number of streams (maximal paths of constant order) of order $k$ in the basin truncated at height $t\le H$.

**Question.** As $H\to\infty$, does the strong Horton law hold, i.e. does $\mathbb E N_k/\mathbb E N_{k+1}$ converge to a constant $R_B$ for each fixed large $k$ (in the sense of Kovchegov and Zaliapin), is the network Tokunaga self-similar with $T_{k}=a\,c^{k-1}$, and what are the exact values of $R_B$, $a$ and $c$? Simulations give $R_B\approx5.2$ and a length ratio $\approx3.0$.

## Why it is still open
Dodds and Rothman (Phys. Rev. E 59, 1999, arXiv cond-mat/9808244) note that while the Scheidegger model's scaling exponents (Hack exponent $2/3$, among others) are known exactly through Takayasu's work on coalescing random walks, there are no analytic results for the Tokunaga ratio $T_1$ or the Horton ratios, which they measure only by simulation. Kovchegov and Zaliapin's theory of random self-similar trees (Probability Surveys 2020; Phys. Rev. E 2022, arXiv 2106.02991) establishes Horton and Tokunaga laws for critical Galton-Watson and geometric branching processes, citing Scheidegger's lattice model only as an earlier conceptual model without deriving its Horton or Tokunaga constants. An OpenAlex and literature check on 2026-12-13 found no 2020-2026 analytic proof of $R_B$, $a$, or $c$ for Scheidegger's coalescing-random-walk tree.

## References
- https://arxiv.org/abs/cond-mat/9808244
- https://doi.org/10.1214/19-PS331
- https://arxiv.org/abs/2106.02991
- https://arxiv.org/abs/math/0311254

## Checks
- format errors: none
- warnings: none
- already on Left to Solve: no (index synced 2026-12-13T03:14:17Z)
