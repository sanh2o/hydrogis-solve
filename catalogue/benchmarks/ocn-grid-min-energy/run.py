"""Certified enclosure of the minimum OCN energy T(n) on the n x n grid, corner outlet, gamma = 1/2.

Definition (same as catalogue/open/physics/ocn-square-lattice-critical-energy-constant.json):
  drainage tree = spanning tree of the n x n grid oriented toward the outlet (0, 0);
  A(v) = number of vertices whose path to the outlet passes through v (v included);
  E = sum over v != outlet of sqrt(A(v));  T(n) = min E over all drainage trees.

Method: n <= 4 is exact by enumerating every spanning tree (192 for n = 3, 100352 for n = 4; the counts are checked
against the matrix-tree theorem). sqrt is never taken in floating point for the result: each sqrt(k) is bracketed by
integer square roots at scale 10^SCALE, so
  lower = min over trees of sum floor(sqrt(A) * 10^SCALE)
  upper = min over trees of sum ceil(sqrt(A) * 10^SCALE)
enclose T(n) exactly. For n >= 5 the run gives a valid upper end from simulated annealing (a real tree) and the
trivial lower end n^2 - 1 (each A(v) >= 1); it is labelled "bound", not "exact".

Contract (Left to Solve style): Python 3.12, stdlib only, no network, one core, < 10 min, < 2 GB.
Last stdout line: {"interval": ["lo", "hi"]} with exact rational endpoints.  Usage: python3 run.py [n] [--all]
"""
import json
import math
import random
import sys
from fractions import Fraction

SCALE = 10**12


def isqrt_bounds(k: int) -> tuple[int, int]:
    """floor and ceil of sqrt(k) * SCALE, exactly."""
    x = k * SCALE * SCALE
    r = math.isqrt(x)
    return r, (r if r * r == x else r + 1)


def grid(n: int):
    idx = lambda i, j: i * n + j
    edges = []
    for i in range(n):
        for j in range(n):
            if i + 1 < n:
                edges.append((idx(i, j), idx(i + 1, j)))
            if j + 1 < n:
                edges.append((idx(i, j), idx(i, j + 1)))
    return n * n, edges


def spanning_trees(nv: int, edges: list[tuple[int, int]]):
    """Yield every spanning tree as a list of edges (include/exclude recursion with rollback union-find)."""
    parent = list(range(nv))
    rank = [0] * nv
    hist = []

    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a

    def union(a, b):
        a, b = find(a), find(b)
        if a == b:
            return False
        if rank[a] < rank[b]:
            a, b = b, a
        hist.append((b, a, rank[a]))
        parent[b] = a
        if rank[a] == rank[b]:
            rank[a] += 1
        return True

    def undo():
        b, a, r = hist.pop()
        parent[b] = b
        rank[a] = r

    need = nv - 1
    m = len(edges)
    chosen = []

    # connectivity prune: excluding an edge is allowed only if its endpoints stay connectable by later edges/chosen
    def connectable(k, a, b):
        p2 = {}

        def f(x):
            while p2.get(x, x) != x:
                x = p2[x]
            return x
        for (u, v) in chosen:
            ru, rv = f(u), f(v)
            if ru != rv:
                p2[ru] = rv
        for (u, v) in edges[k + 1:]:
            ru, rv = f(u), f(v)
            if ru != rv:
                p2[ru] = rv
        return f(a) == f(b)

    def rec(k):
        if len(chosen) == need:
            yield list(chosen)
            return
        if m - k < need - len(chosen):
            return
        u, v = edges[k]
        if union(u, v):
            chosen.append((u, v))
            yield from rec(k + 1)
            chosen.pop()
            undo()
        if connectable(k, u, v):
            yield from rec(k + 1)

    yield from rec(0)


def areas(nv: int, tree_edges, root: int = 0) -> list[int]:
    adj = [[] for _ in range(nv)]
    for u, v in tree_edges:
        adj[u].append(v)
        adj[v].append(u)
    order, par = [root], [-1] * nv
    par[root] = root
    for x in order:
        for y in adj[x]:
            if par[y] == -1:
                par[y] = x
                order.append(y)
    a = [1] * nv
    for x in reversed(order[1:]):
        a[par[x]] += a[x]
    return [a[x] for x in range(nv) if x != root]


def matrix_tree_count(nv, edges) -> int:
    """Number of spanning trees by Kirchhoff's theorem, exact (Fraction Gaussian elimination)."""
    L = [[Fraction(0)] * nv for _ in range(nv)]
    for u, v in edges:
        L[u][u] += 1
        L[v][v] += 1
        L[u][v] -= 1
        L[v][u] -= 1
    M = [row[1:] for row in L[1:]]
    det = Fraction(1)
    size = nv - 1
    for c in range(size):
        p = next((r for r in range(c, size) if M[r][c] != 0), None)
        if p is None:
            return 0
        if p != c:
            M[c], M[p] = M[p], M[c]
            det = -det
        det *= M[c][c]
        for r in range(c + 1, size):
            f = M[r][c] / M[c][c]
            if f:
                M[r] = [M[r][j] - f * M[c][j] for j in range(size)]
    return int(det)


def exact(n: int):
    nv, edges = grid(n)
    fl = {}
    lo_best = hi_best = None
    count = 0
    for t in spanning_trees(nv, edges):
        count += 1
        lo = hi = 0
        for k in areas(nv, t):
            if k not in fl:
                fl[k] = isqrt_bounds(k)
            lo += fl[k][0]
            hi += fl[k][1]
        lo_best = lo if lo_best is None or lo < lo_best else lo_best
        hi_best = hi if hi_best is None or hi < hi_best else hi_best
    expected = matrix_tree_count(nv, edges)
    if count != expected:
        raise SystemExit(f"enumeration error: {count} trees, matrix-tree theorem says {expected}")
    return Fraction(lo_best, SCALE), Fraction(hi_best, SCALE), count


def anneal(n: int, steps: int = 200000, seed: int = 1):
    """Upper bound: simulated annealing over drainage trees (move = re-point one vertex to a neighbour)."""
    rng = random.Random(seed)
    nv = n * n
    nb = [[] for _ in range(nv)]
    for u, v in grid(n)[1]:
        nb[u].append(v)
        nb[v].append(u)
    par = [0] * nv  # start: comb toward (0, 0)
    for v in range(1, nv):
        i, j = divmod(v, n)
        par[v] = (i - 1) * n + j if i > 0 else v - 1

    def energy(p):
        a = [1] * nv
        depth = [None] * nv
        depth[0] = 0
        for v in range(nv):
            path = []
            x = v
            while depth[x] is None:
                path.append(x)
                x = p[x]
                if len(path) > nv:
                    return None
            d = depth[x]
            for y in reversed(path):
                d += 1
                depth[y] = d
        for v in sorted(range(1, nv), key=lambda z: -depth[z]):
            a[p[v]] += a[v]
        return sum(math.sqrt(a[v]) for v in range(1, nv)), a

    e, _ = energy(par)
    best, best_par = e, par[:]
    temp = 1.0
    for s in range(steps):
        v = rng.randrange(1, nv)
        old = par[v]
        par[v] = rng.choice(nb[v])
        r = energy(par)
        if r is None or (r[0] > e and rng.random() >= math.exp((e - r[0]) / temp)):
            par[v] = old
        else:
            e = r[0]
            if e < best:
                best, best_par = e, par[:]
        temp = max(1e-3, 1.0 * (1 - s / steps))
    _, a = energy(best_par)
    hi = sum(isqrt_bounds(a[v])[1] for v in range(1, nv))
    return Fraction(n * n - 1), Fraction(hi, SCALE)


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    n = int(args[0]) if args else 4
    if n <= 4:
        lo, hi, count = exact(n)
        sys.stderr.write(f"n={n}: exact, {count} spanning trees enumerated\n")
    else:
        lo, hi = anneal(n)
        sys.stderr.write(f"n={n}: bound only (annealing upper end, trivial lower end)\n")
    print(json.dumps({"interval": [str(lo), str(hi)]}))


if __name__ == "__main__":
    main()
