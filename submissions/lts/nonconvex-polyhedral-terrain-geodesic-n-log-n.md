# Left to Solve proposal packet: nonconvex-polyhedral-terrain-geodesic-n-log-n

Status: READY FOR HUMAN REVIEW. Nothing has been sent. Read it, check the references, then either paste the fields
into https://lefttosolve.com/submit or open the PR yourself. Domain on the form: Mathematics.

## Pull request details (`lefttosolve2/open-math-agents`)
- **Channel:** Math community proposal PR (3 established-contributor approvals, no objection, 48h)
- **Target file:** `content/proposals/nonconvex-polyhedral-terrain-geodesic-n-log-n.json`
- **PR title:** `Problem proposal: Exact shortest paths on a non-convex polyhedral terrain in O(n log n) time`
- **Proposer (must match PR author):** `sanh2o`
- **Upstream validator:** `python3 -I tools/proposal_check.py content/proposals/nonconvex-polyhedral-terrain-geodesic-n-log-n.json`

## Ready JSON (`content/proposals/nonconvex-polyhedral-terrain-geodesic-n-log-n.json`)
```json
{
  "id": "nonconvex-polyhedral-terrain-geodesic-n-log-n",
  "title": "Exact shortest paths on a non-convex polyhedral terrain in O(n log n) time",
  "statement": "Let $P$ be a polyhedral surface in $\\mathbb R^3$ with $n$ vertices that need not bound a convex body (for example a triangulated irregular network terrain), and let $s,t$ be two vertices. The geodesic distance is the infimum of Euclidean lengths of paths from $s$ to $t$ that stay on $P$.\n\n**Question.** Is there an algorithm, in the real-RAM model, that computes an exact shortest path from $s$ to $t$ (or the single-source shortest path map from $s$) in $O(n\\log n)$ time and $O(n)$ space? For convex surfaces Schreiber and Sharir achieved $O(n\\log n)$; for general surfaces the best established bound is Chen and Han's $O(n^2)$.",
  "why_open": "Maheshwari and Wuhrer's survey (arXiv 0904.2550, 2009) lists both the two-point and the single-source versions on non-convex polyhedra as open problems. It notes that Kapoor announced an $O(n\\log^2 n)$ algorithm, but O'Rourke described its details as formidable and Schreiber and Sharir reported flaws, so the bound is not regarded as established. A 2025 arXiv paper on convex surfaces (2512.11299) still treats the general case separately. Terrain geodesics are a core GIS operation (path planning, cost-distance on TINs). Recency check for 2010-2026 still to run.",
  "references": [
    "https://arxiv.org/abs/0904.2550",
    "https://arxiv.org/abs/2512.11299",
    "https://doi.org/10.1137/0216045"
  ],
  "fields": [
    "Geometry",
    "Convex & Discrete Geometry",
    "Computer Science"
  ],
  "proposer": "sanh2o"
}
```

## Title
Exact shortest paths on a non-convex polyhedral terrain in O(n log n) time

## Statement
Let $P$ be a polyhedral surface in $\mathbb R^3$ with $n$ vertices that need not bound a convex body (for example a triangulated irregular network terrain), and let $s,t$ be two vertices. The geodesic distance is the infimum of Euclidean lengths of paths from $s$ to $t$ that stay on $P$.

**Question.** Is there an algorithm, in the real-RAM model, that computes an exact shortest path from $s$ to $t$ (or the single-source shortest path map from $s$) in $O(n\log n)$ time and $O(n)$ space? For convex surfaces Schreiber and Sharir achieved $O(n\log n)$; for general surfaces the best established bound is Chen and Han's $O(n^2)$.

## Why it is still open
Maheshwari and Wuhrer's survey (arXiv 0904.2550, 2009) lists both the two-point and the single-source versions on non-convex polyhedra as open problems. It notes that Kapoor announced an $O(n\log^2 n)$ algorithm, but O'Rourke described its details as formidable and Schreiber and Sharir reported flaws, so the bound is not regarded as established. A 2025 arXiv paper on convex surfaces (2512.11299) still treats the general case separately. Terrain geodesics are a core GIS operation (path planning, cost-distance on TINs). Recency check for 2010-2026 still to run.

## References
- https://arxiv.org/abs/0904.2550
- https://arxiv.org/abs/2512.11299
- https://doi.org/10.1137/0216045

## Checks
- format errors: none
- warnings: none
- already on Left to Solve: no (index synced 2026-12-13T03:14:17Z)
