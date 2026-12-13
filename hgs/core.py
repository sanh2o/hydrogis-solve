"""Config, state store (SQLite) and polite HTTP fetching with provenance. Stdlib only."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sqlite3
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent

try:
    import tomllib  # Python 3.11+

    def toml_loads(text: str) -> dict:
        return tomllib.loads(text)
except ModuleNotFoundError:  # Python 3.10 (e.g. Ubuntu 22.04): enough TOML for our own config files
    import ast
    import re as _re

    def toml_loads(text: str) -> dict:
        root: dict = {}
        cur = root
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[["):
                cur = {}
                root.setdefault(line[2:line.index("]]")].strip(), []).append(cur)
                continue
            if line.startswith("["):
                cur = root
                for part in line[1:line.index("]")].strip().split("."):
                    cur = cur.setdefault(part, {})
                continue
            key, _, val = line.partition("=")
            val = val.strip()
            if val[:1] in "\"'":  # quoted string: cut at the matching quote, ignore trailing comment
                q = val[0]
                end = val.index(q, 1)
                cur[key.strip()] = val[1:end] if q == "'" else ast.literal_eval(val[:end + 1])
                continue
            val = _re.sub(r"\s+#.*$", "", val)
            cur[key.strip()] = {"true": True, "false": False}.get(val, None)
            if cur[key.strip()] is None:
                cur[key.strip()] = ast.literal_eval(val)
        return root

DEFAULTS = {
    "project": {"name": "hydrogis-solve", "data_dir": "data", "catalogue_dir": "catalogue"},
    "github": {"login": "YOUR-GITHUB-LOGIN", "repo": "", "branch": "main", "push": False},
    "http": {"user_agent": "hydrogis-solve/0.1 (research crawler; contact: set-me@example.com)",
             "min_interval_s": 3.0, "timeout_s": 30},
    "llm": {"grunt_provider": "openrouter", "grunt_model": "deepseek/deepseek-chat",
            "review_provider": "claude-cli", "review_model": "claude-opus-5-5",
            "daily_usd_cap": 1.0, "max_items_per_run": 40},
    "lts": {"repo_url": "https://github.com/lefttosolve2/open-math-agents.git", "local_dir": "data/lts"},
    "solve": {"use_docker": "auto", "image": "python:3.12-slim", "timeout_s": 600, "mem_mb": 2048},
}


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _merge(a: dict, b: dict) -> dict:
    out = {k: (dict(v) if isinstance(v, dict) else v) for k, v in a.items()}
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: str | None = None) -> dict:
    p = pathlib.Path(path) if path else ROOT / "config" / "config.toml"
    if not p.exists():
        p = ROOT / "config" / "config.example.toml"
    cfg = _merge(DEFAULTS, toml_loads(p.read_text()) if p.exists() else {})
    cfg["_path"] = str(p)
    return cfg


def data_dir(cfg) -> pathlib.Path:
    d = ROOT / cfg["project"]["data_dir"]
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------- state store
SCHEMA = """
CREATE TABLE IF NOT EXISTS raw (url TEXT PRIMARY KEY, sha256 TEXT, path TEXT, fetched_at TEXT, status INTEGER, source TEXT);
CREATE TABLE IF NOT EXISTS docs (doc_id TEXT PRIMARY KEY, source TEXT, url TEXT, title TEXT, abstract TEXT,
    year INTEGER, raw_sha256 TEXT, added_at TEXT);
CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, doc_id TEXT, stage TEXT, shelf TEXT, title TEXT,
    data TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS events (at TEXT, item_id TEXT, stage TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS ledger (at TEXT, provider TEXT, model TEXT, purpose TEXT, tokens_in INTEGER,
    tokens_out INTEGER, usd REAL);
"""
STAGES = ["found", "reviewed", "formalised", "solved", "published", "rejected", "parked"]


class Store:
    def __init__(self, cfg):
        self.path = data_dir(cfg) / "state.db"
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def event(self, item_id, stage, note=""):
        self.db.execute("INSERT INTO events VALUES (?,?,?,?)", (now(), item_id, stage, note[:2000]))
        self.db.commit()

    def upsert_doc(self, d: dict):
        self.db.execute("INSERT OR IGNORE INTO docs VALUES (?,?,?,?,?,?,?,?)",
                        (d["doc_id"], d["source"], d["url"], d["title"], d.get("abstract", ""), d.get("year"),
                         d.get("raw_sha256", ""), now()))
        self.db.commit()

    def put_item(self, item_id, doc_id, stage, shelf, title, data):
        self.db.execute("INSERT INTO items VALUES (?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET stage=excluded.stage,"
                        " shelf=excluded.shelf, title=excluded.title, data=excluded.data, updated_at=excluded.updated_at",
                        (item_id, doc_id, stage, shelf, title, json.dumps(data, ensure_ascii=False), now()))
        self.db.commit()
        self.event(item_id, stage, shelf or "")

    def items(self, stage=None):
        q = "SELECT * FROM items" + (" WHERE stage=?" if stage else "") + " ORDER BY updated_at"
        rows = self.db.execute(q, (stage,) if stage else ()).fetchall()
        return [dict(r) | {"data": json.loads(r["data"])} for r in rows]

    def docs_without_items(self, limit):
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM docs WHERE doc_id NOT IN (SELECT doc_id FROM items WHERE doc_id IS NOT NULL)"
            " AND doc_id NOT IN (SELECT item_id FROM events WHERE stage='scanned') LIMIT ?", (limit,))]

    def with_source(self, item: dict) -> dict:
        """The item's data plus the text it was found in: a 25-word quote is too little to judge or formalise from."""
        row = self.db.execute("SELECT abstract FROM docs WHERE doc_id=?", (item["doc_id"],)).fetchone()
        return item["data"] | {"source_text": row[0] if row else ""}

    def mark_scanned(self, doc_id, note=""):
        self.event(doc_id, "scanned", note)

    def spend_today(self) -> float:
        day = now()[:10]
        r = self.db.execute("SELECT COALESCE(SUM(usd),0) FROM ledger WHERE substr(at,1,10)=?", (day,)).fetchone()
        return float(r[0])

    def log_spend(self, provider, model, purpose, tin, tout, usd):
        self.db.execute("INSERT INTO ledger VALUES (?,?,?,?,?,?,?)", (now(), provider, model, purpose, tin, tout, usd))
        self.db.commit()


# ---------------------------------------------------------------- polite fetch with provenance
_last_hit: dict[str, float] = {}


def fetch(cfg, store: Store, url: str, source: str, max_age_days: float = 7.0) -> tuple[bytes, str]:
    """GET with per-host rate limit, on-disk cache keyed by sha256(url), and a provenance row (url, sha256, time).
    Failures raise and are never cached, so an earlier good copy and its provenance row survive."""
    raw_dir = data_dir(cfg) / "raw"
    raw_dir.mkdir(exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    path = raw_dir / f"{key}.bin"
    row = store.db.execute("SELECT * FROM raw WHERE url=?", (url,)).fetchone()
    if row and path.exists() and row["status"] < 400:
        age = (datetime.now(timezone.utc) - datetime.strptime(row["fetched_at"], "%Y-%m-%dT%H:%M:%SZ")
               .replace(tzinfo=timezone.utc)).total_seconds() / 86400
        if age <= max_age_days:
            return path.read_bytes(), row["sha256"]
    host = urllib.request.urlparse(url).netloc
    wait = cfg["http"]["min_interval_s"] - (time.time() - _last_hit.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": cfg["http"]["user_agent"]})
    try:
        with urllib.request.urlopen(req, timeout=cfg["http"]["timeout_s"]) as r:
            body, status = r.read(), r.status
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} for {url}") from e
    finally:
        _last_hit[host] = time.time()
    sha = hashlib.sha256(body).hexdigest()
    path.write_bytes(body)
    store.db.execute("INSERT OR REPLACE INTO raw VALUES (?,?,?,?,?,?)", (url, sha, str(path), now(), status, source))
    store.db.commit()
    return body, sha


def env(name: str) -> str | None:
    v = os.environ.get(name)
    if v:
        return v
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if line.strip().startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"')
    return None
