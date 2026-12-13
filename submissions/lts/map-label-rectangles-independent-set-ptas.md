# Left to Solve proposal packet: map-label-rectangles-independent-set-ptas

Status: READY FOR HUMAN REVIEW. Nothing has been sent. Read it, check the references, then either paste the fields
into https://lefttosolve.com/submit or open the PR yourself. Domain on the form: Mathematics.

## Pull request details (`lefttosolve2/open-math-agents`)
- **Channel:** Math community proposal PR (3 established-contributor approvals, no objection, 48h)
- **Target file:** `content/proposals/map-label-rectangles-independent-set-ptas.json`
- **PR title:** `Problem proposal: A PTAS for maximum independent set of axis-parallel rectangles (fixed-position map labelling)`
- **Proposer (must match PR author):** `sanh2o`
- **Upstream validator:** `python3 -I tools/proposal_check.py content/proposals/map-label-rectangles-independent-set-ptas.json`

## Ready JSON (`content/proposals/map-label-rectangles-independent-set-ptas.json`)
```json
{
  "id": "map-label-rectangles-independent-set-ptas",
  "title": "A PTAS for maximum independent set of axis-parallel rectangles (fixed-position map labelling)",
  "statement": "Given $n$ axis-parallel rectangles in the plane, the problem MISR asks for a largest subset of pairwise interior-disjoint rectangles. It is the fixed-position map-labelling problem of GIS: each candidate label box is a rectangle, and a legible map is an independent set.\n\n**Question.** Does MISR admit a polynomial-time approximation scheme: for every fixed $\\varepsilon>0$, an algorithm running in time polynomial in $n$ that returns an independent set of size at least $(1-\\varepsilon)\\,\\mathrm{OPT}$?",
  "why_open": "MISR is NP-hard. Adamaszek and Wiese gave a quasi-polynomial-time approximation scheme (2013); Chuzhoy and Ene reduced the running time to $n^{O(\\mathrm{poly}(\\log\\log n/\\varepsilon))}$ and state a PTAS as a challenging open problem. Mitchell (FOCS 2021) gave the first constant-factor algorithm (ratio 10) and Galvez, Khan, Mari, Momke, Reddy and Wiese improved it to $2+\\varepsilon$. No PTAS was found in a search on 2026-12-11. Note: well known in algorithms; the proposal adds the map-labelling framing.",
  "references": [
    "https://arxiv.org/abs/1608.00271",
    "https://arxiv.org/abs/2101.00326",
    "https://arxiv.org/abs/2106.00623"
  ],
  "fields": [
    "Convex & Discrete Geometry",
    "Approximation",
    "Computer Science"
  ],
  "proposer": "sanh2o"
}
```

## Title
A PTAS for maximum independent set of axis-parallel rectangles (fixed-position map labelling)

## Statement
Given $n$ axis-parallel rectangles in the plane, the problem MISR asks for a largest subset of pairwise interior-disjoint rectangles. It is the fixed-position map-labelling problem of GIS: each candidate label box is a rectangle, and a legible map is an independent set.

**Question.** Does MISR admit a polynomial-time approximation scheme: for every fixed $\varepsilon>0$, an algorithm running in time polynomial in $n$ that returns an independent set of size at least $(1-\varepsilon)\,\mathrm{OPT}$?

## Why it is still open
MISR is NP-hard. Adamaszek and Wiese gave a quasi-polynomial-time approximation scheme (2013); Chuzhoy and Ene reduced the running time to $n^{O(\mathrm{poly}(\log\log n/\varepsilon))}$ and state a PTAS as a challenging open problem. Mitchell (FOCS 2021) gave the first constant-factor algorithm (ratio 10) and Galvez, Khan, Mari, Momke, Reddy and Wiese improved it to $2+\varepsilon$. No PTAS was found in a search on 2026-12-11. Note: well known in algorithms; the proposal adds the map-labelling framing.

## References
- https://arxiv.org/abs/1608.00271
- https://arxiv.org/abs/2101.00326
- https://arxiv.org/abs/2106.00623

## Checks
- format errors: none
- warnings: none
- already on Left to Solve: no (index synced 2026-12-13T03:14:17Z)
