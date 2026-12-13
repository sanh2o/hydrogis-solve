"""hgs: hydrology/GIS open-problem pipeline. Run `python3 -m hgs <command> --help`."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

from . import llm, stages
from .core import ROOT, Store, fetch, load_config, toml_loads
from .index import write_index
from .validate import CHECKERS


def _sources():
    p = ROOT / "config" / "sources.toml"
    return toml_loads(p.read_text()) if p.exists() else {}


def cmd_validate(cfg, a):
    bad = 0
    for r in stages.catalogue_records(cfg):
        kind = stages.SHELF_KIND.get(r["_shelf"])
        if not kind:
            continue
        clean = {k: v for k, v in r.items() if not k.startswith("_")}
        errs, warns = CHECKERS[kind](clean, pathlib.Path(r["_file"]).name)
        bad += bool(errs)
        print(f"{'FAIL' if errs else 'ok  '} {r['_file']}" + "".join(f"\n     error: {e}" for e in errs)
              + "".join(f"\n     warn:  {w}" for w in warns))
    return 1 if bad else 0


def cmd_linkcheck(cfg, a):
    store = Store(cfg)
    report = {}
    for r in stages.catalogue_records(cfg):
        for u in r.get("references", []):
            if u in report:
                continue
            try:
                if u.startswith("https://doi.org/"):  # publishers often 403 bots: ask the DOI registry instead
                    body, _ = fetch(cfg, store, "https://doi.org/api/handles/" + u[len("https://doi.org/"):],
                                    "linkcheck", max_age_days=30)
                    report[u] = "ok" if json.loads(body).get("responseCode") == 1 else "DOI not registered"
                    continue
                fetch(cfg, store, u, "linkcheck", max_age_days=30)
                report[u] = "ok"
            except Exception as e:  # noqa: BLE001
                report[u] = str(e)[:120]
    for r in stages.catalogue_records(cfg):
        if r["_shelf"] == "atlas" and all(report.get(u) == "ok" for u in r["references"]):
            p = ROOT / r["_file"]
            o = json.loads(p.read_text())
            o["refs_checked"] = True
            p.write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
    (ROOT / "data" / "linkcheck.json").write_text(json.dumps(report, indent=1))
    bad = {u: s for u, s in report.items() if s != "ok"}
    print(f"{len(report) - len(bad)} ok, {len(bad)} failed" + "".join(f"\n  {u}: {s}" for u, s in bad.items()))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="hgs", description=__doc__)
    ap.add_argument("--config", help="path to config.toml (default config/config.toml)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sync-lts", help="clone/update Left to Solve repo and build the duplicate index")
    s.add_argument("--timeout", type=int, default=900, help="seconds allowed for the git fetch")
    c = sp.add_parser("crawl", help="fetch sources listed in config/sources.toml")
    c.add_argument("--per-query", type=int, default=25)
    for name in ("find", "review", "formalise"):
        p = sp.add_parser(name)
        p.add_argument("--limit", type=int, default=None)
        if name == "review":
            p.add_argument("--offline", action="store_true", help="skip the later-work search")
    sp.add_parser("solve", help="re-run certified benchmarks in the sandbox; Lean-check any .lean files")
    p = sp.add_parser("publish", help="write Left to Solve packets, master index, commit (and push if enabled)")
    p.add_argument("--no-git", action="store_true")
    r = sp.add_parser("run", help="all stages in order, with the per-run item cap")
    r.add_argument("--no-crawl", action="store_true")
    r.add_argument("--no-git", action="store_true")
    sp.add_parser("validate", help="format-check every catalogue file against Left to Solve's rules")
    sp.add_parser("linkcheck", help="fetch every reference URL; mark atlas entries whose links all resolve")
    sp.add_parser("index", help="regenerate README_Index.md")
    sp.add_parser("status", help="counts per stage, spend today")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    cap = cfg["llm"]["max_items_per_run"]

    if a.cmd == "validate":
        return cmd_validate(cfg, a)
    if a.cmd == "linkcheck":
        return cmd_linkcheck(cfg, a)
    if a.cmd == "index":
        print(write_index(cfg, Store(cfg))[:400] + "\n...")
        return 0
    store = Store(cfg)
    if a.cmd == "sync-lts":
        k = stages.sync_lts(cfg, a.timeout)
        print(f"Left to Solve index: {len(k['ids'])} ids, {len(k['titles'])} titles")
    elif a.cmd == "crawl":
        print("documents added/seen:", stages.crawl(cfg, store, _sources(), a.per_query))
    elif a.cmd == "find":
        print("candidates:", stages.find(cfg, store, a.limit or 10 * cap))
    elif a.cmd == "review":
        print("reviewed:", stages.review(cfg, store, a.limit or cap, offline=a.offline))
    elif a.cmd == "formalise":
        print("formalised:", stages.formalise(cfg, store, a.limit or cap))
    elif a.cmd == "solve":
        for res in stages.solve(cfg, store):
            print(json.dumps(res))
    elif a.cmd == "publish":
        print(stages.publish(cfg, store, git=not a.no_git))
    elif a.cmd == "run":
        try:
            if not a.no_crawl:
                print("crawl:", stages.crawl(cfg, store, _sources()))
            print("find:", stages.find(cfg, store, 10 * cap))
            print("review:", stages.review(cfg, store, cap))
            print("formalise:", stages.formalise(cfg, store, cap))
        except llm.BudgetExceeded as e:
            print("stopped early:", e, file=sys.stderr)
        for res in stages.solve(cfg, store):
            print("solve:", json.dumps(res))
        print("publish:", stages.publish(cfg, store, git=not a.no_git))
    elif a.cmd == "status":
        for row in store.db.execute("SELECT stage, COUNT(*) FROM items GROUP BY stage"):
            print(f"{row[0]:>12}: {row[1]}")
        print(f"docs: {store.db.execute('SELECT COUNT(*) FROM docs').fetchone()[0]}; "
              f"spend today: ${store.spend_today():.3f} of ${cfg['llm']['daily_usd_cap']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
