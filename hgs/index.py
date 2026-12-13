"""Writes README_Index.md: the master index and summary of the catalogue and pipeline state (regenerated, never
hand-edited)."""
from __future__ import annotations

import json

from .core import ROOT, now
from .validate import CHECKERS

SHELF_TITLE = {
    "open-physics": "Open candidates — Left to Solve physics format",
    "open-math": "Open candidates — Left to Solve math-proposal format",
    "atlas": "Rediscovery atlas (own GitHub; not for Left to Solve)",
    "parked": "Parked (real questions that fail the contract test)",
}


def write_index(cfg, store=None) -> str:
    from .stages import SHELF_KIND, catalogue_records, lts_known

    recs = catalogue_records(cfg)
    lts = lts_known(cfg)
    lines = [
        "# hydrogis-solve — Master index and summary",
        "",
        f"_Generated {now()} by `hgs index`. Do not edit by hand._",
        "",
        "## Summary",
        "",
        "| Shelf | Count | Goes to |",
        "|---|---|---|",
    ]
    goes = {"open-physics": "Left to Solve (human-submitted packet)", "open-math": "Left to Solve (human-submitted packet)",
            "atlas": "own GitHub", "parked": "own GitHub (watch list)"}
    short = {"open-physics": "Open — physics format", "open-math": "Open — math format", "atlas": "Rediscovery atlas",
             "parked": "Parked"}
    for s in SHELF_TITLE:
        lines.append(f"| {short[s]} | {sum(r['_shelf'] == s for r in recs)} | {goes[s]} |")
    bdir = ROOT / cfg["project"]["catalogue_dir"] / "benchmarks"
    benches = sorted(p for p in bdir.glob("*/") if (p / "run.py").exists()) if bdir.exists() else []
    lines.append(f"| Benchmarks (local solve) | {len(benches)} | own GitHub |")
    lines += ["", f"Left to Solve duplicate index last synced: {lts['synced_at'] or 'never (run `hgs sync-lts`)'}", ""]

    for s, title in SHELF_TITLE.items():
        group = [r for r in recs if r["_shelf"] == s]
        if not group:
            continue
        lines += [f"## {title}", ""]
        if s in SHELF_KIND:
            lines += ["| Id | Title | Format check | File |", "|---|---|---|---|"]
            for r in group:
                clean = {k: v for k, v in r.items() if not k.startswith("_")}
                errs, warns = CHECKERS[SHELF_KIND[s]](clean, r["_file"].rsplit("/", 1)[-1])
                chk = "errors: " + "; ".join(errs) if errs else ("ok" + (f" ({len(warns)} warning)" if warns else ""))
                lines.append(f"| `{r['id']}` | {r['title']} | {chk} | [{r['_file']}]({r['_file']}) |")
        else:
            lines += ["| Id | Title | Why parked / twin | File |", "|---|---|---|---|"]
            for r in group:
                why = r.get("why_parked") or r.get("twin_object", "")
                lines.append(f"| `{r['id']}` | {r['title']} | {why} | [{r['_file']}]({r['_file']}) |")
        lines.append("")

    if benches:
        lines += ["## Benchmarks", "", "| Benchmark | Last verdict | Sandbox | Claimed interval |", "|---|---|---|---|"]
        for b in benches:
            res = json.loads((b / "result.json").read_text()) if (b / "result.json").exists() else {}
            claim = json.loads((b / "claim.json").read_text())["interval"] if (b / "claim.json").exists() else "-"
            rel = b.relative_to(ROOT)
            lines.append(f"| [{b.name}]({rel}/README.md) | {res.get('verdict', 'not run')} | {res.get('sandbox', '-')}"
                         f" | {claim} |")
        lines.append("")

    if store is not None:
        rows = store.db.execute("SELECT stage, COUNT(*) FROM items GROUP BY stage").fetchall()
        docs = store.db.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
        spend = store.db.execute("SELECT COALESCE(SUM(usd),0) FROM ledger").fetchone()[0]
        lines += ["## Pipeline state", "", f"Documents crawled: {docs}. LLM spend to date: ${spend:.2f}.", "",
                  "| Stage | Items |", "|---|---|"] + [f"| {r[0]} | {r[1]} |" for r in rows] + [""]
    text = "\n".join(lines)
    (ROOT / "README_Index.md").write_text(text)
    return text
