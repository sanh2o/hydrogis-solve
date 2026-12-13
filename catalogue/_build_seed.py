"""Writes the seed catalogue (hand-curated 2026-12-11). Re-run only to regenerate the seed; the pipeline adds new
files beside these. Each record goes into one of four shelves:

  open/physics/  Left to Solve physics format, a candidate to propose (human gate before submitting)
  open/math/     Left to Solve math-proposal format, a candidate to propose (human gate)
  atlas/         rediscoveries: a hydrology/GIS object that is the same as a known object elsewhere (own GitHub)
  parked/        real open questions that fail the contract test (vague, or nothing a machine can check)
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
LOGIN = "YOUR-GITHUB-LOGIN"  # replaced by `hgs formalise --set-proposer` from config.toml

physics = [
    {
        "id": "ocn-square-lattice-critical-energy-constant",
        "title": "Leading constant of the minimum energy of optimal channel networks on the square lattice at the critical exponent",
        "statement": (
            "Let $\\Lambda_n=\\{1,\\dots,n\\}^2$ with nearest-neighbour edges and a fixed outlet vertex $o$ at a corner. "
            "A *drainage tree* is a spanning tree of $\\Lambda_n$ with every edge oriented toward $o$. For a vertex $v$ let "
            "$A(v)$ be its drained area: the number of vertices whose oriented path to $o$ passes through $v$, counting $v$. "
            "The energy of the tree with exponent $\\gamma$ is $E_\\gamma=\\sum_{v\\ne o}A(v)^{\\gamma}$, the optimal channel "
            "network (OCN) functional of Rinaldo and Rodriguez-Iturbe. Let $T(n)$ be the minimum of $E_{1/2}$ over all "
            "drainage trees. For $d=2$ the exponent $\\gamma=1/2$ is the critical value $1-1/d$, where Balister et al. "
            "(PNAS 2018, Theorem 4) prove $T(n)=\\Theta(n^2\\log n)$.\n\n"
            "**Question.** Determine $c=\\lim_{n\\to\\infty}T(n)/(n^2\\log_2 n)$, or at least narrow the interval for "
            "$c_-=\\liminf$ and $c_+=\\limsup$. The checkable form is a rigorous enclosure of $c_-$."
        ),
        "why_open": (
            "Balister, Balogh, Bertuzzo, Bollobas, Caldarelli, Maritan, Mastrandrea, Morris and Rinaldo (PNAS 115, 2018) "
            "determine the minimum OCN energy on $[n]^d$ only up to a constant factor and call closing the gap to a factor "
            "$1+o(1)$ an interesting and likely difficult challenge. Their proof gives, for $d=2,\\gamma=1/2$, an upper "
            "bound of order $n^2(\\log_2 n+1)$ and a lower bound of order $(\\gamma/27)n^2\\log_3 n$, so $c$ is only known to "
            "lie in a wide interval. Earlier work (Colaiori, Flammini, Maritan, Banavar 1997) found the global minimum "
            "numerically for small lattices only. No 2019-2026 paper closing the gap was found (search of 2026-12-11)."
        ),
        "references": [
            "https://doi.org/10.1073/pnas.1804484115",
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC6042144",
            "https://arxiv.org/abs/cond-mat/9610004",
        ],
        "fields": ["Statistical Mechanics", "Mathematical Physics", "Fluid Dynamics"],
        "verify": "certified",
        "quantity": (
            "$c_-=\\liminf_{n\\to\\infty}T(n)/(n^2\\log_2 n)$ for the corner-outlet square lattice and $\\gamma=1/2$ as "
            "defined in the statement (dimensionless). Output a closed rational interval proved to contain $c_-$; "
            "progress is raising the lower end or lowering the upper end."
        ),
        "verify_note": (
            "README must prove a reduction from $c_-$ to finite computations (for example a recursive lower-bound "
            "lemma in the style of Balister et al. Eq. 9 with constants made explicit); run.py then evaluates those finite "
            "quantities in exact or interval arithmetic. Convention check needed: reconcile outlet position and whether "
            "the outlet term is counted with Balister et al. before proposing."
        ),
        "authors": ["Andrea Rinaldo", "Ignacio Rodriguez-Iturbe"],
        "year": 2018,
        "proposer": LOGIN,
    },
]

math = [
    {
        "id": "scheidegger-river-network-horton-tokunaga-ratios",
        "title": "Horton and Tokunaga ratios of Scheidegger's random river network",
        "statement": (
            "Scheidegger's model: on the lattice $L=\\{(x,t)\\in\\mathbb Z\\times\\mathbb Z_{\\ge0}: x+t \\text{ even}\\}$ each "
            "site $(x,t)$ with $t\\ge1$ drains to $(x-1,t-1)$ or $(x+1,t-1)$ with probability $1/2$ each, independently. "
            "Equivalently the drainage paths are coalescing simple random walks run downward. The sites draining into "
            "$(0,0)$ form a random rooted tree in which every vertex has at most two upstream neighbours. Give it "
            "Horton-Strahler orders (leaves have order 1; a vertex whose two upstream branches have equal order $k$ gets "
            "order $k+1$, otherwise it keeps the larger order), and let $N_k$ be the number of streams (maximal paths of "
            "constant order) of order $k$ in the basin truncated at height $t\\le H$.\n\n"
            "**Question.** As $H\\to\\infty$, does the strong Horton law hold, i.e. does $\\mathbb E N_k/\\mathbb E N_{k+1}$ "
            "converge to a constant $R_B$ for each fixed large $k$ (in the sense of Kovchegov and Zaliapin), is the "
            "network Tokunaga self-similar with $T_{k}=a\\,c^{k-1}$, and what are the exact values of $R_B$, $a$ and "
            "$c$? Simulations give $R_B\\approx5.2$ and a length ratio $\\approx3.0$."
        ),
        "why_open": (
            "Dodds and Rothman (Phys. Rev. E 59, 1999, arXiv cond-mat/9808244) note that while the Scheidegger model's "
            "scaling exponents (Hack exponent $2/3$, among others) are known exactly through Takayasu's work on "
            "coalescing random walks, there are no analytic results for the Tokunaga ratio $T_1$ or the Horton ratios, "
            "which they measure only by simulation. Kovchegov and Zaliapin's theory of random self-similar trees "
            "(Probability Surveys 2020; Phys. Rev. E 2022) gives conditions under which Horton laws follow from "
            "self-similarity under Horton pruning, but whether the Scheidegger tree satisfies them is not established "
            "there. Recency check for a 2020-2026 resolution still to be run by the pipeline's review stage."
        ),
        "references": [
            "https://arxiv.org/abs/cond-mat/9808244",
            "https://doi.org/10.1214/19-PS331",
            "https://arxiv.org/abs/2106.02991",
            "https://arxiv.org/abs/math/0311254",
        ],
        "fields": ["Probability", "Combinatorics", "Mathematical Physics"],
        "authors": ["Peter Sheridan Dodds", "Daniel H. Rothman"],
        "year": 1999,
        "proposer": LOGIN,
    },
    {
        "id": "nonconvex-polyhedral-terrain-geodesic-n-log-n",
        "title": "Exact shortest paths on a non-convex polyhedral terrain in O(n log n) time",
        "statement": (
            "Let $P$ be a polyhedral surface in $\\mathbb R^3$ with $n$ vertices that need not bound a convex body (for "
            "example a triangulated irregular network terrain), and let $s,t$ be two vertices. The geodesic distance is "
            "the infimum of Euclidean lengths of paths from $s$ to $t$ that stay on $P$.\n\n"
            "**Question.** Is there an algorithm, in the real-RAM model, that computes an exact shortest path from $s$ "
            "to $t$ (or the single-source shortest path map from $s$) in $O(n\\log n)$ time and $O(n)$ space? For convex "
            "surfaces Schreiber and Sharir achieved $O(n\\log n)$; for general surfaces the best established bound is "
            "Chen and Han's $O(n^2)$."
        ),
        "why_open": (
            "Maheshwari and Wuhrer's survey (arXiv 0904.2550, 2009) lists both the two-point and the single-source "
            "versions on non-convex polyhedra as open problems. It notes that Kapoor announced an $O(n\\log^2 n)$ "
            "algorithm, but O'Rourke described its details as formidable and Schreiber and Sharir reported flaws, so the "
            "bound is not regarded as established. A 2025 arXiv paper on convex surfaces (2512.11299) still treats the "
            "general case separately. Terrain geodesics are a core GIS operation (path planning, cost-distance on "
            "TINs). Recency check for 2010-2026 still to run."
        ),
        "references": [
            "https://arxiv.org/abs/0904.2550",
            "https://arxiv.org/abs/2512.11299",
            "https://doi.org/10.1137/0216045",
        ],
        "fields": ["Computational Geometry", "Algorithms"],
        "proposer": LOGIN,
    },
    {
        "id": "map-label-rectangles-independent-set-ptas",
        "title": "A PTAS for maximum independent set of axis-parallel rectangles (fixed-position map labelling)",
        "statement": (
            "Given $n$ axis-parallel rectangles in the plane, the problem MISR asks for a largest subset of pairwise "
            "interior-disjoint rectangles. It is the fixed-position map-labelling problem of GIS: each candidate label "
            "box is a rectangle, and a legible map is an independent set.\n\n"
            "**Question.** Does MISR admit a polynomial-time approximation scheme: for every fixed $\\varepsilon>0$, an "
            "algorithm running in time polynomial in $n$ that returns an independent set of size at least "
            "$(1-\\varepsilon)\\,\\mathrm{OPT}$?"
        ),
        "why_open": (
            "MISR is NP-hard. Adamaszek and Wiese gave a quasi-polynomial-time approximation scheme (2013); Chuzhoy "
            "and Ene reduced the running time to $n^{O(\\mathrm{poly}(\\log\\log n/\\varepsilon))}$ and state a PTAS as a "
            "challenging open problem. Mitchell (FOCS 2021) gave the first constant-factor algorithm (ratio 10) and "
            "Galvez, Khan, Mari, Momke, Reddy and Wiese improved it to $2+\\varepsilon$. No PTAS was found in a search on "
            "2026-12-11. Note: well known in algorithms; the proposal adds the map-labelling framing."
        ),
        "references": [
            "https://arxiv.org/abs/1608.00271",
            "https://arxiv.org/abs/2101.00326",
            "https://arxiv.org/abs/2106.00623",
        ],
        "fields": ["Computational Geometry", "Approximation Algorithms"],
        "proposer": LOGIN,
    },
]

atlas = [
    ("thiessen-polygons-are-voronoi-cells", "Thiessen rainfall polygons are Voronoi cells",
     "Thiessen polygons (areal rainfall weighting from gauges)", "Voronoi diagram / Dirichlet tessellation",
     "Computational geometry",
     "Thiessen (1911) assigned each point of a basin to its nearest rain gauge to weight gauge totals. The regions are "
     "exactly the Voronoi cells of the gauge set (Voronoi 1908, Dirichlet 1850). Consequence: every Voronoi result "
     "(O(n log n) construction, Delaunay duality, natural-neighbour interpolation) applies to gauge networks unchanged.",
     ["https://en.wikipedia.org/wiki/Voronoi_diagram", "https://doi.org/10.1515/crll.1908.134.198"],
     "1850/1908/1911"),
    ("strahler-order-is-ershov-register-number", "Horton-Strahler stream order equals the Ershov register number",
     "Horton-Strahler order of a stream network", "Ershov number: registers needed to evaluate an expression tree",
     "Compilers / analytic combinatorics",
     "On a binary tree the Strahler order of the root is the minimum number of registers needed to evaluate the "
     "corresponding arithmetic expression without stores (Ershov 1958). Flajolet, Raoult and Vuillemin (1979) computed "
     "its average for random trees, which gives the expected order of Shreve-random river networks: log4 of the number "
     "of sources plus a bounded oscillating term.",
     ["https://doi.org/10.1029/TR038i006p00913", "https://doi.org/10.1145/368892.368907",
      "https://en.wikipedia.org/wiki/Strahler_number"], "1957/1958"),
    ("kriging-is-gaussian-process-regression", "Kriging is Gaussian process regression",
     "Ordinary / simple kriging of groundwater heads, rainfall, ore grades", "Gaussian process regression (BLUP, Wiener-Kolmogorov prediction)",
     "Statistics / machine learning",
     "Simple kriging with a known covariance is the posterior mean of a Gaussian process; the kriging variance is its "
     "posterior variance; the variogram is the GP covariance re-expressed. Machine-learning tools for GP kernels, "
     "sparse approximations and hyperparameter fitting therefore transfer directly to geostatistics.",
     ["https://doi.org/10.2113/gsecongeo.58.8.1246", "https://gaussianprocess.org/gpml/"], "1951/1963"),
    ("unit-hydrograph-is-lti-impulse-response", "The unit hydrograph is the impulse response of a linear time-invariant system",
     "Sherman's unit hydrograph", "Impulse response and convolution of LTI systems",
     "Signal processing / control",
     "Sherman (1932) assumed proportionality and superposition of direct runoff and time invariance of the basin "
     "response. Those are exactly the LTI axioms; the unit hydrograph is the impulse response and storm runoff is its "
     "convolution with effective rainfall. Deconvolution, transfer-function identification and stability results from "
     "control theory apply.",
     ["https://en.wikipedia.org/wiki/Unit_hydrograph", "https://en.wikipedia.org/wiki/Linear_time-invariant_system"], "1932"),
    ("nash-cascade-is-gamma-distribution", "Nash's cascade of linear reservoirs gives the gamma density",
     "Nash instantaneous unit hydrograph (n equal linear reservoirs in series)", "Gamma (Erlang) distribution",
     "Probability",
     "The outflow of n identical linear reservoirs with constant k after a unit impulse is t^(n-1) e^(-t/k) / (k^n "
     "Gamma(n)), the gamma density: the sum of n independent exponential residence times. Moment matching for Nash "
     "parameters is the method of moments for the gamma distribution.",
     ["https://en.wikipedia.org/wiki/Gamma_distribution", "https://en.wikipedia.org/wiki/Hydrograph"], "1957"),
    ("theis-well-function-is-exponential-integral", "The Theis well function is the exponential integral E1",
     "Theis drawdown solution for a pumped confined aquifer", "Heat conduction from a line source; exponential integral E1",
     "Mathematical physics",
     "Theis (1935), helped by C. I. Lubin, took the line-source solution of heat conduction and mapped temperature to "
     "head and diffusivity to transmissivity over storativity. W(u) is E1(u). A documented, deliberate transfer: the "
     "model case for what the pipeline looks for.",
     ["https://doi.org/10.1029/TR016i002p00519", "https://en.wikipedia.org/wiki/Exponential_integral"], "1935"),
    ("green-ampt-solved-by-lambert-w", "Green-Ampt cumulative infiltration has a closed form in the Lambert W function",
     "Implicit Green-Ampt infiltration equation", "Lambert W function, branch W_-1",
     "Special functions",
     "The implicit Green-Ampt relation between time and cumulative infiltration is solved exactly by the W_-1 branch of "
     "the Lambert W function (Barry, Parlange and coworkers). Iterative solvers in hydrological models can be replaced "
     "by W evaluations, and approximations to W give infiltration approximations and back.",
     ["https://doi.org/10.1016/j.advwatres.2005.03.010", "https://en.wikipedia.org/wiki/Lambert_W_function"], "1911/2002"),
    ("dem-depression-filling-priority-flood-rediscovered", "Priority-Flood depression filling was rediscovered several times within GIS",
     "DEM depression (pit) filling", "Priority-queue flooding, the same algorithm as morphological watershed by immersion",
     "Image processing / algorithms",
     "Barnes, Lehman and Mulla (2014) showed that several published depression-filling and watershed-labelling methods "
     "are variants of one priority-queue algorithm, and gave the optimal O(n log n) form (O(n) for integer "
     "elevations). The same flooding idea underlies the image-processing watershed transform (Vincent and Soille 1991).",
     ["https://doi.org/10.1016/j.cageo.2013.04.024", "https://arxiv.org/abs/1511.04463", "https://doi.org/10.1109/34.87344"],
     "1991/2014"),
    ("douglas-peucker-is-ramer", "Douglas-Peucker line simplification is Ramer's algorithm",
     "Douglas-Peucker cartographic line generalisation", "Ramer's polygonal approximation (pattern recognition)",
     "Computer vision",
     "Douglas and Peucker (1973, Canadian Cartographer) and Ramer (1972, Computer Graphics and Image Processing) "
     "published the same recursive farthest-point split within about a year. Worst-case and Hershberger-Snoeyink "
     "O(n log n) analyses apply to both names.",
     ["https://doi.org/10.3138/FM57-6770-U75U-7727", "https://en.wikipedia.org/wiki/Ramer%E2%80%93Douglas%E2%80%93Peucker_algorithm"], "1972/1973"),
    ("scheidegger-network-is-coalescing-random-walks", "Scheidegger's river network is a system of coalescing random walks",
     "Scheidegger random drainage network", "Coalescing random walks; scaling limit is the Brownian web",
     "Probability",
     "Each Scheidegger drainage path is a simple random walk run downslope, and two paths merge when they meet: the "
     "network is the coalescing random walk system. Exact exponents such as Hack's 2/3 follow; its diffusive scaling "
     "limit is the Brownian web of Toth-Werner and Fontes-Isopi-Newman-Ravishankar.",
     ["https://arxiv.org/abs/math/0311254", "https://arxiv.org/abs/cond-mat/9808244"], "1967/2004"),
    ("muskingum-cunge-is-diffusion-wave", "Muskingum-Cunge routing is a numerical diffusion-wave scheme",
     "Muskingum channel routing", "Finite-difference scheme for the convection-diffusion (diffusion-wave) equation",
     "Numerical analysis",
     "Cunge (1969) showed that the Muskingum storage equation is a finite-difference scheme for the kinematic wave whose "
     "numerical diffusion can be matched to the physical diffusion of the diffusion-wave equation, which fixes K and X "
     "from channel properties. Stability and accuracy theory for difference schemes then applies to routing.",
     ["https://doi.org/10.1080/00221686909500264"], "1938/1969"),
    ("horton-bifurcation-ratio-four-is-random-tree-statistics", "Horton's bifurcation ratio near 4 is a property of random trees",
     "Horton law of stream numbers with ratio about 4", "Strahler statistics of uniformly random binary trees",
     "Combinatorics",
     "Shreve's topologically random networks give a bifurcation ratio tending to 4 with no geomorphic input; Kirchner "
     "(1993) argued Horton's laws are statistically inevitable for most branching networks. The mathematics is the "
     "Strahler-number theory of random binary trees, shared with the Ershov-number entry above.",
     ["https://doi.org/10.1086/627137", "https://doi.org/10.1214/19-PS331"], "1966/1993"),
]

parked = [
    {"id": "watershed-random-landscape-sle-kappa", "title": "Watersheds of uncorrelated random landscapes as SLE curves",
     "why_parked": "no machine-checkable contract: a rigorous enclosure of kappa or of the fractal dimension 1.2168 is not "
                   "reachable by a sandboxed computation, and a Lean proof is far beyond reach",
     "summary": "Daryaei, Araujo, Schrenk, Rouhani and Herrmann (PRL 109, 2012) give numerical evidence that the watershed "
                "is SLE with kappa = 1.734 +/- 0.005, the only physical example with kappa < 2; fractal dimension "
                "1.2168 +/- 0.0005 (Fehr et al.). Proving conformal invariance is open.",
     "references": ["https://arxiv.org/abs/1206.3159", "https://doi.org/10.1103/PhysRevLett.109.218701",
                    "https://arxiv.org/abs/1504.02898"]},
    {"id": "hierarchical-branching-harris-path-correlations",
     "title": "Correlation structure of the Harris path of the hierarchical branching process",
     "why_parked": "stated as 'describe' rather than a yes/no question or a quantity; needs a sharper formulation first",
     "summary": "Kovchegov and Zaliapin (arXiv 1608.05032, Section 7) ask for the correlation structure of the Harris "
                "path of self-similar hierarchical branching processes and for a continuum limit preserving "
                "self-similarity. A sharpened sub-question (for example a specific covariance at lag one) could pass.",
     "references": ["https://arxiv.org/abs/1608.05032"]},
    {"id": "twenty-three-unsolved-problems-in-hydrology",
     "title": "The 23 unsolved problems in hydrology (Bloschl et al. 2019)",
     "why_parked": "science questions about real catchments; the settling evidence is observational, so nothing a "
                   "sandbox or Lean can check. Useful as a crawl seed for sub-questions that are mathematical.",
     "summary": "A community list of open scientific questions in hydrology (time variability, space variability, "
                "scaling, extremes, interfaces, measurement, modelling).",
     "references": ["https://doi.org/10.1080/02626667.2019.1620507"]},
]


def dump(path: pathlib.Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for p in physics:
        dump(ROOT / "open" / "physics" / f"{p['id']}.json", p)
    for p in math:
        dump(ROOT / "open" / "math" / f"{p['id']}.json", p)
    for (i, title, dom, twin, field, mapping, refs, years) in atlas:
        dump(ROOT / "atlas" / f"{i}.json", {"id": i, "title": title, "domain_object": dom, "twin_object": twin,
                                             "twin_field": field, "mapping": mapping, "references": refs,
                                             "status": "documented", "years": years, "refs_checked": False})
    for p in parked:
        dump(ROOT / "parked" / f"{p['id']}.json", p)
    print("seed written")
