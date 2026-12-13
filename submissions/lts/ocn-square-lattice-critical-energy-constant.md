# Left to Solve proposal packet: ocn-square-lattice-critical-energy-constant

Status: READY FOR HUMAN REVIEW. Nothing has been sent. Read it, check the references, then either paste the fields
into https://lefttosolve.com/submit or open the PR yourself. Domain on the form: Physics.

## Pull request details (`lefttosolve2/open-math-agents`)
- **Channel:** Physics track (maintainer-curated via `tools/physics_curate.py` or `https://lefttosolve.com/submit`)
- **Target file:** `content/physics/problems/ocn-square-lattice-critical-energy-constant.json`
- **PR title:** `Physics problem proposal: Leading constant of the minimum energy of optimal channel networks on the square lattice at the critical exponent`
- **Proposer (must match PR author):** `sanh2o`
- **Upstream validator:** `python3 -I tools/physics_check.py content/physics/problems/ocn-square-lattice-critical-energy-constant.json`

## Ready JSON (`content/physics/problems/ocn-square-lattice-critical-energy-constant.json`)
```json
{
  "id": "ocn-square-lattice-critical-energy-constant",
  "title": "Leading constant of the minimum energy of optimal channel networks on the square lattice at the critical exponent",
  "statement": "Let $\\Lambda_n=\\{1,\\dots,n\\}^2$ be the $n\\times n$ grid with edges between vertices at $\\ell_\\infty$-distance $1$ (eight-neighbour / D8 lattice) and fixed root/outlet vertex $o=(1,1)$. A *drainage tree* is a spanning tree $T$ of $\\Lambda_n$ rooted at $o$. For each vertex $v\\in\\Lambda_n$ let $A_v(T)$ be its drained area: the number of vertices $u\\in\\Lambda_n$ whose path to $o$ in $T$ passes through $v$ (counting $v$ itself, so $A_o(T)=n^2$). The optimal channel network (OCN) energy of $T$ with exponent $\\gamma\\in(0,1)$ is $E_\\gamma(T)=\\sum_{v\\in\\Lambda_n}A_v(T)^\\gamma$, introduced by Rodriguez-Iturbe and Rinaldo. Let $T(n)=\\min_T E_{1/2}(T)$ over all spanning trees of $\\Lambda_n$. For $d=2$, $\\gamma=1/2$ is the critical exponent $1-1/d$, where Balister et al. (PNAS 2018, Theorem 4) prove $T(n)=\\Theta(n^2\\log n)$.\n\n**Question.** Determine $c=\\lim_{n\\to\\infty}T(n)/(n^2\\log_2 n)$, or narrow the rigorous interval for $c_-=\\liminf_{n\\to\\infty}T(n)/(n^2\\log_2 n)$ and $c_+=\\limsup_{n\\to\\infty}T(n)/(n^2\\log_2 n)$. The checkable target is a rigorous rational enclosure of $c_-$ strictly tighter than $[1/(54\\log_2 3),\\, 1]$.",
  "why_open": "Balister, Balogh, Bertuzzo, Bollobas, Caldarelli, Maritan, Mastrandrea, Morris and Rinaldo (PNAS 115, 2018, Theorem 4) determine $T(n,d,\\gamma)$ on the $\\ell_\\infty$-distance-1 grid $[n]^d$ up to a constant factor and explicitly state that decreasing the gap between the upper and lower bounds to a factor $1+o(1)$ is an interesting and likely difficult challenge. For $d=2,\\gamma=1/2$, their recursive upper bound (Eq. 8) gives $T(2^k)\\le (2^k)^2(k+1)$, implying $c_-\\le 1$, while their subcube lower bound (Eq. 9) gives $T(n)\\ge (1/54)\\,n^2\\log_3 n - 2$, implying $c_-\\ge 1/(54\\log_2 3)\\approx 0.01168$. Earlier work (Colaiori, Flammini, Maritan, Banavar 1997) treated $\\gamma\\ne 1/2$ on the orthogonal grid and small lattices numerically. An OpenAlex and literature check on 2026-12-13 found no 2019-2026 paper narrowing these asymptotic constants.",
  "references": [
    "https://doi.org/10.1073/pnas.1804484115",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC6042144",
    "https://arxiv.org/abs/cond-mat/9610004"
  ],
  "fields": [
    "Statistical Mechanics",
    "Mathematical Physics",
    "Fluid Dynamics"
  ],
  "verify": "certified",
  "quantity": "$c_-=\\liminf_{n\\to\\infty}T(n)/(n^2\\log_2 n)$ on the $\\ell_\\infty$-distance-1 grid $[n]^2$ with root $(1,1)$, $\\gamma=1/2$, and $E_{1/2}(T)=\\sum_{v\\in[n]^2}A_v(T)^{1/2}$ (dimensionless; including or excluding the outlet term $n=o(n^2\\log n)$ leaves $c_-$ unchanged). Output a closed rational interval $[a,b]$ proved to contain $c_-$; progress is raising $a$ above $1/(54\\log_2 3)\\approx 0.01168$ or lowering $b$ below $1$.",
  "verify_note": "README.md proves the reduction from $c_-$ to finite computations (e.g. a recursive subcube/forest lower-bound lemma in the style of Balister et al. Eq. 9 with explicit constants, and/or an explicit self-similar upper-bound family on $[n]^2$ with $\\ell_\\infty$-distance-1 edges). run.py certifies the finite base-case constants and evaluates the resulting rational interval $[a,b]$ in exact or interval arithmetic (10 min, 1 core, 2 GB, no network).",
  "authors": [
    "Andrea Rinaldo",
    "Ignacio Rodriguez-Iturbe"
  ],
  "year": 2018,
  "proposer": "sanh2o"
}
```

## Title
Leading constant of the minimum energy of optimal channel networks on the square lattice at the critical exponent

## Statement
Let $\Lambda_n=\{1,\dots,n\}^2$ be the $n\times n$ grid with edges between vertices at $\ell_\infty$-distance $1$ (eight-neighbour / D8 lattice) and fixed root/outlet vertex $o=(1,1)$. A *drainage tree* is a spanning tree $T$ of $\Lambda_n$ rooted at $o$. For each vertex $v\in\Lambda_n$ let $A_v(T)$ be its drained area: the number of vertices $u\in\Lambda_n$ whose path to $o$ in $T$ passes through $v$ (counting $v$ itself, so $A_o(T)=n^2$). The optimal channel network (OCN) energy of $T$ with exponent $\gamma\in(0,1)$ is $E_\gamma(T)=\sum_{v\in\Lambda_n}A_v(T)^\gamma$, introduced by Rodriguez-Iturbe and Rinaldo. Let $T(n)=\min_T E_{1/2}(T)$ over all spanning trees of $\Lambda_n$. For $d=2$, $\gamma=1/2$ is the critical exponent $1-1/d$, where Balister et al. (PNAS 2018, Theorem 4) prove $T(n)=\Theta(n^2\log n)$.

**Question.** Determine $c=\lim_{n\to\infty}T(n)/(n^2\log_2 n)$, or narrow the rigorous interval for $c_-=\liminf_{n\to\infty}T(n)/(n^2\log_2 n)$ and $c_+=\limsup_{n\to\infty}T(n)/(n^2\log_2 n)$. The checkable target is a rigorous rational enclosure of $c_-$ strictly tighter than $[1/(54\log_2 3),\, 1]$.

## Why it is still open
Balister, Balogh, Bertuzzo, Bollobas, Caldarelli, Maritan, Mastrandrea, Morris and Rinaldo (PNAS 115, 2018, Theorem 4) determine $T(n,d,\gamma)$ on the $\ell_\infty$-distance-1 grid $[n]^d$ up to a constant factor and explicitly state that decreasing the gap between the upper and lower bounds to a factor $1+o(1)$ is an interesting and likely difficult challenge. For $d=2,\gamma=1/2$, their recursive upper bound (Eq. 8) gives $T(2^k)\le (2^k)^2(k+1)$, implying $c_-\le 1$, while their subcube lower bound (Eq. 9) gives $T(n)\ge (1/54)\,n^2\log_3 n - 2$, implying $c_-\ge 1/(54\log_2 3)\approx 0.01168$. Earlier work (Colaiori, Flammini, Maritan, Banavar 1997) treated $\gamma\ne 1/2$ on the orthogonal grid and small lattices numerically. An OpenAlex and literature check on 2026-12-13 found no 2019-2026 paper narrowing these asymptotic constants.

## References
- https://doi.org/10.1073/pnas.1804484115
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6042144
- https://arxiv.org/abs/cond-mat/9610004

## Verification contract (certified)
README.md proves the reduction from $c_-$ to finite computations (e.g. a recursive subcube/forest lower-bound lemma in the style of Balister et al. Eq. 9 with explicit constants, and/or an explicit self-similar upper-bound family on $[n]^2$ with $\ell_\infty$-distance-1 edges). run.py certifies the finite base-case constants and evaluates the resulting rational interval $[a,b]$ in exact or interval arithmetic (10 min, 1 core, 2 GB, no network).

## Quantity
$c_-=\liminf_{n\to\infty}T(n)/(n^2\log_2 n)$ on the $\ell_\infty$-distance-1 grid $[n]^2$ with root $(1,1)$, $\gamma=1/2$, and $E_{1/2}(T)=\sum_{v\in[n]^2}A_v(T)^{1/2}$ (dimensionless; including or excluding the outlet term $n=o(n^2\log n)$ leaves $c_-$ unchanged). Output a closed rational interval $[a,b]$ proved to contain $c_-$; progress is raising $a$ above $1/(54\log_2 3)\approx 0.01168$ or lowering $b$ below $1$.

## Checks
- format errors: none
- warnings: none
- already on Left to Solve: no (index synced 2026-12-13T03:14:17Z)
