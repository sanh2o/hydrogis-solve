"""Format checks for Left to Solve problem files.

Python port of checkProposal() in lefttosolve2/open-math-agents lib/physics-core.ts (read 2026-12-11).
If their rules change, `hgs sync-lts` pulls the repo and `hgs selftest` re-runs the fixtures; update this file then.

Three kinds of file are checked:
  physics  -> content/physics/problems/<id>.json   (verify: lean | certified, quantity required for certified)
  math     -> content/proposals/<id>.json           (no verify/quantity; fields from Left to Solve's 42-field list)
  atlas    -> our own "rediscovery" records          (not for Left to Solve; own GitHub only)
"""
from __future__ import annotations

import re
import unicodedata

PHYSICS_FIELDS = [
    "Classical Mechanics", "Fluid Dynamics", "Electromagnetism & Optics", "Statistical Mechanics", "Thermodynamics",
    "Condensed Matter", "Quantum Mechanics", "Quantum Information", "Quantum Field Theory", "Particle Physics",
    "Nuclear Physics", "Atomic & Molecular", "General Relativity", "Cosmology", "Astrophysics", "Plasma Physics",
    "Nonlinear Dynamics & Chaos", "Mathematical Physics", "Quantum Gravity", "Soft Matter & Biophysics",
    "Computational Physics",
]
MATH_FIELDS = [
    "Algebraic Geometry", "Algebraic Topology", "Analysis", "Approximation", "Associative Rings",
    "Calculus of Variations", "Category Theory", "Combinatorics", "Commutative Algebra", "Complex Analysis",
    "Computational Complexity", "Computer Science", "Convex & Discrete Geometry", "Differential Geometry",
    "Dynamical Systems", "Field Theory", "Functional Analysis", "Game Theory & Economics", "General Algebra",
    "General Topology", "Geometry", "Graph Theory", "Group Theory", "Harmonic Analysis",
    "Information & Communication", "K-Theory", "Linear Algebra", "Logic & Foundations", "Manifolds",
    "Measure & Integration", "Number Theory", "Operator Theory", "Order & Lattices", "PDEs",
    "Potential Theory", "Probability", "Quantum Theory", "Real Functions", "Representation Theory",
    "Sequences & Series", "Special Functions", "Topological Groups",
]
VERIFY_KINDS = ["lean", "certified", "reproducible", "review"]
CATALOGUE_KINDS = ["lean", "certified"]

PHYS_REQUIRED = ["id", "title", "statement", "why_open", "references", "fields", "verify", "verify_note", "proposer"]
PHYS_OPTIONAL = ["quantity", "authors", "year"]
MATH_REQUIRED = ["id", "title", "statement", "why_open", "references", "fields", "proposer"]
MATH_OPTIONAL = ["authors", "year"]
ATLAS_REQUIRED = ["id", "title", "domain_object", "twin_object", "twin_field", "mapping", "references", "status"]
ATLAS_OPTIONAL = ["years", "notes", "refs_checked", "lean_hint"]

ID_RE = re.compile(r"[a-z0-9][a-z0-9-]{4,70}")
URL_RE = re.compile(r"https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/[^\x00-\x20\x7f-\x9f   -​  "
                    r"  　﻿<>\"'()\[\]`]*)?")
LOGIN_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
BAD_RE = re.compile(r"<[\t\n\v\f\r ]*/?[\t\n\v\f\r ]*[a-zA-Z!]|javascript:|data:|\\(?:href|url|includegraphics|input|"
                    r"include|write|def|catcode)\b", re.I | re.A)
PIPELINE_TALK_RE = re.compile(r"\b(the (item|candidate)\b|(supplied|quoted) (quote|text)|not (been )?(verified|checked) "
                              r"here)", re.I)
LIMITS = {"title": (8, 160), "statement": (80, 8000), "why_open": (40, 3000), "verify_note": (30, 600),
          "quantity": (10, 600), "mapping": (40, 3000)}
PLACEHOLDER_LOGINS = {"your-github-login", "your-login", "changeme"}


def norm_title(t: str) -> str:
    """Duplicate key for titles; same rule as normTitle() upstream."""
    s = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\$[^$]*\$", " ", s)
    s = re.sub(r"\b(the|a|an|conjecture|problem|question|on|of|is|it|true|that)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s if len(s) >= 8 else ""


def _text(o: dict, k: str, errs: list[str]) -> str:
    v = o.get(k)
    lo, hi = LIMITS[k]
    if not isinstance(v, str) or not (lo <= len(v.strip()) <= hi):
        errs.append(f"{k}: text of {lo} to {hi} characters")
        return ""
    if BAD_RE.search(v):
        errs.append(f"{k}: no HTML, links or TeX file commands; use markdown and math only")
    return v


def _common(o: dict, filename: str | None, errs: list[str]) -> None:
    i = o.get("id")
    if not isinstance(i, str) or not ID_RE.fullmatch(i):
        errs.append("id: 5 to 71 characters, lowercase letters, digits and hyphens")
    elif filename is not None and filename != f"{i}.json":
        errs.append(f"the file must be named {i}.json")
    refs = o.get("references")
    if (not isinstance(refs, list) or not 1 <= len(refs) <= 10
            or not all(isinstance(u, str) and len(u) <= 400 and URL_RE.fullmatch(u) for u in refs)):
        errs.append("references: 1 to 10 https links")


def _authors_year(o: dict, errs: list[str]) -> None:
    if "authors" in o:
        a = o["authors"]
        if (not isinstance(a, list) or len(a) > 10
                or not all(isinstance(x, str) and 1 <= len(x) <= 80 and not BAD_RE.search(x) for x in a)):
            errs.append("authors: up to 10 names of the people who posed the problem")
    if "year" in o:
        y = o["year"]
        if not isinstance(y, int) or isinstance(y, bool) or not 1600 <= y <= 2100:
            errs.append("year: the year the problem was posed")


def _keys(o: dict, req: list[str], opt: list[str], errs: list[str]) -> bool:
    missing = sorted(k for k in req if k not in o)
    unknown = sorted(k for k in o if k not in req and k not in opt)
    if missing:
        errs.append("missing keys: " + ", ".join(missing))
    if unknown:
        errs.append("unknown keys: " + ", ".join(unknown))
    return not errs


def _proposer(o: dict, author: str | None, errs: list[str], warns: list[str]) -> None:
    p = o.get("proposer")
    if not isinstance(p, str) or not LOGIN_RE.fullmatch(p):
        errs.append("proposer: your GitHub login")
    else:
        if author and p.lower() != author.lower():
            errs.append(f"proposer must be the pull request's author (@{author})")
        if p.lower() in PLACEHOLDER_LOGINS:
            warns.append("proposer is still a placeholder; set [github] login in config/config.toml")


def check_physics(o, filename=None, author=None, known=None):
    """Returns (errors, warnings). Errors mirror upstream exactly; warnings are ours."""
    errs: list[str] = []
    warns: list[str] = []
    if not isinstance(o, dict):
        return ["the file must hold one JSON object"], warns
    if not _keys(o, PHYS_REQUIRED, PHYS_OPTIONAL, errs):
        return errs, warns
    _common(o, filename, errs)
    title = _text(o, "title", errs)
    for k in ("statement", "why_open", "verify_note"):
        _text(o, k, errs)
    f = o.get("fields")
    if (not isinstance(f, list) or not 1 <= len(f) <= 3 or not all(x in PHYSICS_FIELDS for x in f)
            or len(set(f)) != len(f)):
        errs.append("fields: 1 to 3 different fields of " + ", ".join(sorted(PHYSICS_FIELDS)))
    v = o.get("verify")
    if v not in VERIFY_KINDS:
        errs.append("verify: one of " + ", ".join(VERIFY_KINDS))
    elif v in ("certified", "reproducible"):
        if "quantity" not in o:
            errs.append(f"quantity: required when verify is {v}")
        else:
            _text(o, "quantity", errs)
    elif "quantity" in o:
        errs.append("quantity: only for the certified and reproducible contracts")
    if v in VERIFY_KINDS and v not in CATALOGUE_KINDS:
        warns.append(f"verify={v}: the catalogue only lists lean and certified problems")
    _proposer(o, author, errs, warns)
    _authors_year(o, errs)
    _dup(o, title, known, errs)
    return errs, warns


def check_math(o, filename=None, author=None, known=None):
    errs: list[str] = []
    warns: list[str] = []
    if not isinstance(o, dict):
        return ["the file must hold one JSON object"], warns
    if not _keys(o, MATH_REQUIRED, MATH_OPTIONAL, errs):
        return errs, warns
    _common(o, filename, errs)
    title = _text(o, "title", errs)
    _text(o, "statement", errs)
    _text(o, "why_open", errs)
    f = o.get("fields")
    if (not isinstance(f, list) or not 1 <= len(f) <= 3 or not all(x in MATH_FIELDS for x in f)
            or len(set(f)) != len(f)):
        errs.append("fields: 1 to 3 different fields of " + ", ".join(MATH_FIELDS))
    _proposer(o, author, errs, warns)
    _authors_year(o, errs)
    _dup(o, title, known, errs)
    return errs, warns


def check_atlas(o, filename=None, author=None, known=None):
    errs: list[str] = []
    warns: list[str] = []
    if not isinstance(o, dict):
        return ["the file must hold one JSON object"], warns
    if not _keys(o, ATLAS_REQUIRED, ATLAS_OPTIONAL, errs):
        return errs, warns
    _common(o, filename, errs)
    _text(o, "title", errs)
    _text(o, "mapping", errs)
    if o.get("status") not in ("documented", "candidate", "verified"):
        errs.append("status: documented | candidate | verified")
    if "years" in o and not (isinstance(o["years"], str) and 4 <= len(o["years"]) <= 40):
        errs.append('years: one short string, e.g. "1957/1958"')
    for k in ("title", "domain_object", "twin_object", "mapping"):
        if PIPELINE_TALK_RE.search(str(o[k])):
            errs.append(f"{k}: talks about the pipeline's input (item, candidate, quote); state the mathematics only")
    if not o.get("refs_checked"):
        warns.append("references not yet link-checked (run `hgs linkcheck`)")
    return errs, warns


def _dup(o, title, known, errs):
    if known and not errs:
        if o["id"] in known.get("ids", set()):
            errs.append(f"id {o['id']} is already used")
        if title and norm_title(title) in known.get("titles", set()):
            errs.append("a problem with the same title is already listed")


CHECKERS = {"physics": check_physics, "math": check_math, "atlas": check_atlas}
