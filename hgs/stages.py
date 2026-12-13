"""The pipeline stages: crawl -> find -> review -> formalise -> solve -> publish.

Each stage reads items at the previous stage from the SQLite store and is safe to re-run (idempotent).
Human gates: nothing is ever sent to Left to Solve. Proposals become ready-to-paste packets in submissions/lts/.
Pushing to your own GitHub happens only when [github] push = true.
"""
from __future__ import annotations

import gzip
import json
import pathlib
import re
import subprocess
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

from . import llm
from .core import ROOT, Store, data_dir, fetch, now
from .solve import _frac, check_certified, lean_check, run_sandboxed, solve  # noqa: F401
from .validate import CHECKERS, norm_title

SHELF_DIR = {"open-physics": "open/physics", "open-math": "open/math", "atlas": "atlas", "parked": "parked",
             "benchmark": "benchmarks"}
SHELF_KIND = {"open-physics": "physics", "open-math": "math", "atlas": "atlas"}

OPEN_PAT = re.compile(
    r"(remains? (an? )?(open|unsolved|unknown)|open (problem|question)s?|we conjecture|conjectured? that|"
    r"it is (not known|unknown|unclear) whether|no (analytic(al)?|rigorous|exact|closed[- ]form) (result|solution|"
    r"proof|expression)s?|has not been (proved|proven|established|derived)|lacks? a (rigorous|formal) (proof|"
    r"derivation)|it would be interesting to (prove|determine|show))", re.I)
MATCH_PAT = re.compile(r"(equivalent to the|is identical to|is the same as|rediscover|independently (derived|"
                       r"discovered)|known in the (physics|mathematics|statistics|computer science) literature|"
                       r"isomorphic to|reduces exactly to)", re.I)
DOMAIN_PAT = re.compile(r"(hydrolog|river|stream network|drainage|watershed|catchment|aquifer|groundwater|"
                        r"infiltration|runoff|hydrograph|flood|terrain|digital elevation|\bDEM\b|\bGIS\b|geospatial|"
                        r"kriging|geostatist|cartograph|map projection|polyline simplification|horton|strahler|"
                        r"tokunaga|channel network|geomorpholog|porous media)", re.I)


# ---------------------------------------------------------------- crawl
def _openalex_abstract(inv) -> str:
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        self._skip += tag in ("script", "style")

    def handle_endtag(self, tag):
        self._skip -= tag in ("script", "style") and self._skip > 0

    def handle_data(self, d):
        if not self._skip:
            self.parts.append(d)


def _fetch_source(cfg, store, url, source, **kw) -> tuple[bytes, str] | None:
    """fetch() for the crawl: one source being down is reported, and the other sources still run."""
    try:
        return fetch(cfg, store, url, source, **kw)
    except Exception as e:  # noqa: BLE001
        print(f"crawl: skipped {url}: {e}", file=sys.stderr)
        store.event(url, "crawl-error", str(e))
        return None


def crawl(cfg, store: Store, sources: dict, limit_per_query: int = 25) -> int:
    n = 0
    for q in sources.get("arxiv", []):
        url = ("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q["query"], "max_results": q.get("max", limit_per_query),
             "sortBy": "relevance"}))
        got = _fetch_source(cfg, store, url, "arxiv")
        if not got:
            continue
        body, sha = got
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for e in ET.fromstring(body).findall("a:entry", ns):
            aid = e.findtext("a:id", "", ns).rsplit("/", 1)[-1]
            store.upsert_doc({"doc_id": f"arxiv:{aid}", "source": "arxiv", "url": f"https://arxiv.org/abs/{aid}",
                              "title": " ".join(e.findtext("a:title", "", ns).split()),
                              "abstract": " ".join(e.findtext("a:summary", "", ns).split()),
                              "year": int(e.findtext("a:published", "0000", ns)[:4] or 0), "raw_sha256": sha})
            n += 1
    for q in sources.get("openalex", []):
        params = {"search": q["search"], "per-page": q.get("max", limit_per_query)}
        if q.get("filter"):
            params["filter"] = q["filter"]
        if cfg["http"].get("mailto"):
            params["mailto"] = cfg["http"]["mailto"]
        got = _fetch_source(cfg, store, "https://api.openalex.org/works?" + urllib.parse.urlencode(params), "openalex")
        if not got:
            continue
        body, sha = got
        for w in json.loads(body).get("results", []):
            ab = _openalex_abstract(w.get("abstract_inverted_index"))
            if not ab:
                continue
            store.upsert_doc({"doc_id": "openalex:" + w["id"].rsplit("/", 1)[-1], "source": "openalex",
                              "url": w.get("doi") or w["id"], "title": w.get("display_name") or "",
                              "abstract": ab, "year": w.get("publication_year"), "raw_sha256": sha})
            n += 1
    for p in sources.get("pages", []):
        got = _fetch_source(cfg, store, p["url"], "page", max_age_days=30)
        if not got:
            continue
        body, sha = got
        t = _Text()
        t.feed(body.decode("utf-8", "replace"))
        text = re.sub(r"\s+", " ", " ".join(t.parts))
        for i in range(0, len(text), 4000):  # chunk long pages into reviewable pieces
            store.upsert_doc({"doc_id": f"page:{sha[:12]}:{i // 4000}", "source": "page", "url": p["url"],
                              "title": p.get("title", p["url"]), "abstract": text[i:i + 4000], "raw_sha256": sha})
            n += 1
    return n


def sync_lts(cfg, timeout: int = 900) -> dict:
    """Clone or update Left to Solve's public repo and build the duplicate index (ids + normalised titles)."""
    d = ROOT / cfg["lts"]["local_dir"]
    try:
        if (d / ".git").exists():  # shallow refresh; the repo moves fast and full history is large
            subprocess.run(["git", "-C", str(d), "fetch", "--depth", "1", "-q", "origin"], check=True, timeout=timeout)
            subprocess.run(["git", "-C", str(d), "reset", "--hard", "-q", "FETCH_HEAD"], check=True, timeout=120)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "clone", "--depth", "1", "-q", cfg["lts"]["repo_url"], str(d)], check=True,
                           timeout=timeout)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        if not (d / "data" / "catalog.json").exists():
            raise
        print(f"sync-lts: refresh failed ({e.__class__.__name__}); indexing the existing copy", file=sys.stderr)
    ids, titles = set(), set()
    for fname in ("catalog.json", "extra.json"):
        p = d / "data" / fname
        if p.exists():
            for prob in json.loads(p.read_text()).get("problems", []):
                ids.add(str(prob.get("id", "")))
                titles.add(norm_title(prob.get("title", "")))
    ex2 = d / "data" / "extra2.json"  # long tail: OEIS, MathOverflow, Math.SE, arXiv abstracts; rows = [id, title, ...]
    if ex2.exists():
        for row in json.loads(ex2.read_text()).get("rows", []):
            if isinstance(row, list) and len(row) > 1:
                ids.add(str(row[0]))
                titles.add(norm_title(str(row[1])))
    ex3 = d / "data" / "extra3.json.gz"  # MathOverflow open questions; rows = [mo_id, title, ...]
    if ex3.exists():
        with gzip.open(ex3, "rt", encoding="utf-8") as f:
            for row in json.load(f).get("rows", []):
                if isinstance(row, list) and len(row) > 1:
                    ids.add(f"mo-{row[0]}")
                    titles.add(norm_title(str(row[1])))
    for f in (d / "data" / "sources").glob("*.json"):
        try:
            for o in json.loads(f.read_text()):
                if isinstance(o, dict) and o.get("title"):
                    titles.add(norm_title(o["title"]))
        except (json.JSONDecodeError, TypeError):
            pass
    for f in list((d / "content").glob("*/problems/*.json")) + list((d / "content" / "proposals").glob("*.json")):
        try:
            o = json.loads(f.read_text())
            ids.add(o.get("id", ""))
            titles.add(norm_title(o.get("title", "")))
        except (json.JSONDecodeError, AttributeError):
            pass
    known = {"ids": sorted(i for i in ids if i), "titles": sorted(t for t in titles if t), "synced_at": now()}
    (data_dir(cfg) / "lts_known.json").write_text(json.dumps(known))
    return known


def lts_known(cfg) -> dict:
    f = data_dir(cfg) / "lts_known.json"
    k = json.loads(f.read_text()) if f.exists() else {"ids": [], "titles": [], "synced_at": None}
    return {"ids": set(k["ids"]), "titles": set(k["titles"]), "synced_at": k.get("synced_at")}


def known_index(cfg) -> dict:
    k = lts_known(cfg)
    own = catalogue_records(cfg)
    return {"ids": set(k["ids"]) | {r["id"] for r in own},
            "titles": set(k["titles"]) | {norm_title(r.get("title", "")) for r in own}}


# ---------------------------------------------------------------- find
def _slug(s: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")[:70] or "item"


class _Failures:
    """One bad item must not stop a stage, but three failures in a row mean the model or the network is down."""

    def __init__(self, store, stage):
        self.store, self.stage, self.row = store, stage, 0

    def ok(self):
        self.row = 0

    def add(self, item_id, e) -> bool:
        """Log the error (the item keeps its stage, so the next run retries it). True: give up for this run."""
        self.row += 1
        self.store.event(item_id, f"{self.stage}-error", str(e))
        print(f"{self.stage}: {item_id}: {str(e)[:200]}", file=sys.stderr)
        if self.row >= 3:
            print(f"{self.stage}: stopped after 3 failures in a row; the rest waits for the next run", file=sys.stderr)
        return self.row >= 3


def find(cfg, store: Store, limit: int) -> int:
    use_llm = llm.available(cfg, "grunt")
    made = waiting = 0
    fails = _Failures(store, "find")
    for d in store.docs_without_items(limit):
        text = f"{d['title']}. {d['abstract']}"
        open_hits = [m.group(0) for m in OPEN_PAT.finditer(text)]
        match_hits = [m.group(0) for m in MATCH_PAT.finditer(text)]
        if not DOMAIN_PAT.search(text) or not (open_hits or match_hits):
            store.mark_scanned(d["doc_id"], "no domain+signal")
            continue
        if not use_llm:  # leave it unscanned: a regex hit alone is too thin for the review model to judge
            waiting += 1
            continue
        try:
            r = llm.call(cfg, store, "grunt", "find", llm.prompt("find", title=d["title"], text=d["abstract"],
                                                                 url=d["url"]))
            cands = r.get("candidates", [])[:3]
        except llm.BudgetExceeded:
            raise
        except Exception as e:  # noqa: BLE001
            if fails.add(d["doc_id"], e):
                break
            continue
        fails.ok()
        for c in cands:
            iid = _slug(c.get("title", d["title"]))
            store.put_item(iid, d["doc_id"], "found", "", c.get("title", d["title"]),
                           {"candidate": c, "doc": {k: d[k] for k in ("doc_id", "url", "title", "year")},
                            "signals": {"open": open_hits, "match": match_hits}})
            made += 1
        store.mark_scanned(d["doc_id"], f"{len(cands)} candidates")
    if waiting:
        print(f"find: no grunt model available; {waiting} documents wait", file=sys.stderr)
    return made


# ---------------------------------------------------------------- review
def _similar(a: str, b: str) -> float:
    ta, tb = set(re.findall(r"[a-z0-9]{4,}", a.lower())), set(re.findall(r"[a-z0-9]{4,}", b.lower()))
    return len(ta & tb) / max(1, len(ta | tb))


def _later_work(cfg, store, title: str, year) -> list[dict]:
    """Papers after the source that might resolve it: OpenAlex search on the title, from the source year on.
    Raises when the search fails: an empty list must mean "nothing found", never "not checked"."""
    params = {"search": title[:200], "per-page": 8, "sort": "relevance_score:desc"}
    if year:
        params["filter"] = f"from_publication_date:{int(year)}-01-01"
    body, _ = fetch(cfg, store, "https://api.openalex.org/works?" + urllib.parse.urlencode(params), "openalex")
    return [{"title": w.get("display_name"), "year": w.get("publication_year"), "url": w.get("doi") or w["id"]}
            for w in json.loads(body).get("results", [])]


def review(cfg, store: Store, limit: int, offline: bool = False) -> int:
    known = known_index(cfg)
    if not llm.available(cfg, "review"):
        print("review: no review model available; items stay at 'found'", file=sys.stderr)
        return 0
    done = 0
    fails = _Failures(store, "review")
    for it in store.items("found")[:limit]:
        title = it["title"]
        dup = norm_title(title) in known["titles"] or any(_similar(title, t) > 0.7 for t in known["titles"])
        if dup:
            store.put_item(it["id"], it["doc_id"], "rejected", "", title, it["data"] | {"reason": "duplicate"})
            continue
        try:
            later = [] if offline else _later_work(cfg, store, title, it["data"]["doc"].get("year"))
            r = llm.call(cfg, store, "review", "review", llm.prompt(
                "review", item=store.with_source(it), later_work="NOT SEARCHED (offline run)" if offline else later))
        except llm.BudgetExceeded:
            raise
        except Exception as e:  # noqa: BLE001
            if fails.add(it["id"], e):
                break
            continue
        fails.ok()
        shelf = r.get("shelf", "parked")
        stage = "reviewed" if shelf in SHELF_DIR and shelf != "parked" else ("parked" if shelf == "parked" else "rejected")
        store.put_item(it["id"], it["doc_id"], stage, shelf, title, it["data"] | {"review": r, "later_work": later})
        done += 1
    return done


# ---------------------------------------------------------------- formalise
def _draft(cfg, store, kind: str, item: dict) -> tuple[dict | None, list, list]:
    """(record, errors, warnings) after at most one repair round; record None when the model declines (too vague)."""
    def check(answer):
        rec = answer.get("record", answer)
        if not isinstance(rec, dict):
            return None, [answer.get("reason") or "model returned no record"], []
        if kind != "atlas":
            rec["proposer"] = cfg["github"]["login"]
        return rec, *CHECKERS[kind](rec, f"{rec.get('id')}.json", known=known_index(cfg))
    rec, errs, warns = check(llm.call(cfg, store, "grunt", "formalise", llm.prompt("formalise", kind=kind, item=item)))
    if rec and errs:  # one repair round by the review model, with the checker's messages
        rec, errs, warns = check(llm.call(cfg, store, "review", "formalise_fix",
                                          llm.prompt("formalise_fix", kind=kind, record=rec, errors=errs)))
    return rec, errs, warns


def formalise(cfg, store: Store, limit: int) -> int:
    done = 0
    fails = _Failures(store, "formalise")
    for it in store.items("reviewed")[:limit]:
        shelf = it["shelf"]
        if shelf == "benchmark":  # benchmarks are hand-built folders; record only
            store.put_item(it["id"], it["doc_id"], "formalised", shelf, it["title"], it["data"])
            continue
        kind = SHELF_KIND[shelf]
        try:
            rec, errs, warns = _draft(cfg, store, kind, store.with_source(it))
        except llm.BudgetExceeded:
            raise
        except Exception as e:  # noqa: BLE001
            if fails.add(it["id"], e):
                break
            continue
        fails.ok()
        if rec is None:
            store.put_item(it["id"], it["doc_id"], "parked", shelf, it["title"], it["data"] | {"reason": errs[0]})
            continue
        if errs:
            store.put_item(it["id"], it["doc_id"], "reviewed", shelf, it["title"],
                           it["data"] | {"formalise_errors": errs})
            continue
        path = ROOT / cfg["project"]["catalogue_dir"] / SHELF_DIR[shelf] / f"{rec['id']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
        store.put_item(it["id"], it["doc_id"], "formalised", shelf, rec["title"],
                       it["data"] | {"file": str(path.relative_to(ROOT)), "warnings": warns})
        done += 1
    return done


# ---------------------------------------------------------------- publish
def catalogue_records(cfg) -> list[dict]:
    base = ROOT / cfg["project"]["catalogue_dir"]
    recs = []
    for shelf, sub in SHELF_DIR.items():
        if shelf == "benchmark":
            continue
        for f in sorted((base / sub).glob("*.json")):
            o = json.loads(f.read_text())
            o["_shelf"], o["_file"] = shelf, str(f.relative_to(ROOT))
            recs.append(o)
    return recs


LTS_PACKET = """# Left to Solve proposal packet: {id}

Status: READY FOR HUMAN REVIEW. Nothing has been sent. Read it, check the references, then either paste the fields
into https://lefttosolve.com/submit or open the PR yourself. Domain on the form: {domain}.

## Pull request details (`lefttosolve2/open-math-agents`)
- **Channel:** {channel}
- **Target file:** `{target_path}`
- **PR title:** `{pr_title}`
- **Proposer (must match PR author):** `{proposer}`
- **Upstream validator:** `{validator_cmd}`

## Ready JSON (`{target_path}`)
```json
{payload_json}
```

## Title
{title}

## Statement
{statement}

## Why it is still open
{why_open}

## References
{refs}
{extra}"""


def publish(cfg, store: Store, git: bool = True) -> dict:
    sub = ROOT / "submissions" / "lts"
    sub.mkdir(parents=True, exist_ok=True)
    lts = lts_known(cfg)
    reviews = {it["data"]["file"]: it["data"].get("review", {}) for it in store.items() if it["data"].get("file")}
    n = 0
    for r in catalogue_records(cfg):
        if r["_shelf"] not in ("open-physics", "open-math"):
            continue
        kind = SHELF_KIND[r["_shelf"]]
        clean = {k: v for k, v in r.items() if not k.startswith("_")}
        errs, warns = CHECKERS[kind](clean, pathlib.Path(r["_file"]).name)
        extra = ""
        if kind == "physics":
            extra = (f"\n## Verification contract ({r['verify']})\n{r['verify_note']}\n"
                     + (f"\n## Quantity\n{r['quantity']}\n" if r.get("quantity") else ""))
            target_path = f"content/physics/problems/{r['id']}.json"
            pr_title = f"Physics problem proposal: {r['title']}"
            validator_cmd = f"python3 -I tools/physics_check.py {target_path}"
            channel = "Physics track (maintainer-curated via `tools/physics_curate.py` or `https://lefttosolve.com/submit`)"
        else:
            target_path = f"content/proposals/{r['id']}.json"
            pr_title = f"Problem proposal: {r['title']}"
            validator_cmd = f"python3 -I tools/proposal_check.py {target_path}"
            channel = "Math community proposal PR (3 established-contributor approvals, no objection, 48h)"
        extra += f"\n## Checks\n- format errors: {errs or 'none'}\n- warnings: {warns or 'none'}\n"
        dup = r["id"] in lts["ids"] or norm_title(r["title"]) in lts["titles"]
        extra += (f"- already on Left to Solve: {'YES, do not submit' if dup else 'no'}"
                  f" (index synced {lts['synced_at'] or 'never: run hgs sync-lts'})\n")
        rv = reviews.get(r["_file"])
        if rv:  # the human gate: what the reviewer could not confirm, and what to search before submitting
            extra += (f"\n## Openness: {rv.get('openness', 'unclear')} (model verdict, not a certificate)\n"
                      f"{rv.get('reasons', '')}\n\nSearch before submitting:\n"
                      + "".join(f"- {q}\n" for q in rv.get("recency_queries", [])))
        (sub / f"{r['id']}.md").write_text(LTS_PACKET.format(
            id=r["id"], domain="Physics" if kind == "physics" else "Mathematics", channel=channel,
            target_path=target_path, pr_title=pr_title, proposer=clean.get("proposer", ""),
            validator_cmd=validator_cmd, payload_json=json.dumps(clean, indent=2, ensure_ascii=False),
            title=r["title"], statement=r["statement"], why_open=r["why_open"],
            refs="\n".join(f"- {u}" for u in r["references"]), extra=extra))
        n += 1
    from .index import write_index
    write_index(cfg, store)
    pushed = False
    if git and (ROOT / ".git").exists():
        subprocess.run(["git", "-C", str(ROOT), "add", "catalogue", "submissions", "README_Index.md"], check=False)
        c = subprocess.run(["git", "-C", str(ROOT), "commit", "-q", "-m", f"hgs publish {now()}"],
                           capture_output=True, text=True)
        if c.returncode == 0 and cfg["github"]["push"] and cfg["github"]["repo"]:
            pushed = subprocess.run(["git", "-C", str(ROOT), "push", "-q", "origin", cfg["github"]["branch"]]
                                    ).returncode == 0
    return {"packets": n, "pushed": pushed}
