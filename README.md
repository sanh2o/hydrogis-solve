# hydrogis-solve

The pipeline finds open problems and hidden rediscoveries in hydrology and GIS, states them in Left to Solve's
format, tries the computable ones locally, and publishes to your own GitHub. It is built to run unattended on
`orch` (the Hetzner VPS), but it never sends anything to a third party without a human.

```
crawl ──► find ──► review ──► formalise ──► solve ──► publish
arXiv     regex +   Claude:     LtS JSON +    sandboxed   own GitHub repo + master index
OpenAlex  cheap     openness,   format check  run.py /    + ready-to-paste Left to Solve packets
pages     LLM       shelf       (1 repair)    Lean check  (human submits)
```

## Shelves (where each item ends up)

| Shelf | Meaning | Destination |
|---|---|---|
| `open/physics` | Open question about a precise model, with a Lean or certified-interval contract | Left to Solve physics (you submit) |
| `open/math` | Precise open mathematical question, stated as open in a citable source | Left to Solve math proposals (you submit) |
| `atlas` | Hydrology/GIS object that equals a known object elsewhere | Own GitHub |
| `benchmarks` | Finite computations with no published open status (e.g. exact optima for small n) | Own GitHub |
| `parked` | Real open question that fails the contract test (vague, or settled only by observation) | Own GitHub (watch list) |

## Quick start on orch

```bash
git clone https://github.com/sanh2o/hydrogis-solve.git
cd hydrogis-solve
bash scripts/install_orch.sh               # stdlib only (Python 3.10+); checks docker, git, claude, lake
cp config/config.example.toml config/config.toml   # set github.login, http.mailto, repo
echo 'OPENROUTER_API_KEY=...' > .env
python3 -m unittest tests.test_all         # 14 offline tests, ~6 s
python3 -m hgs sync-lts                    # Left to Solve duplicate index
python3 -m hgs run                         # all stages, capped by llm.max_items_per_run and daily_usd_cap
```

Weekly unattended runs: `sudo cp systemd/hgs.* /etc/systemd/system/ && sudo systemctl enable --now hgs.timer`.

## Commands

| Command | What it does |
|---|---|
| `hgs sync-lts` | Clone or pull Left to Solve's public repo; build the id/title duplicate index |
| `hgs crawl` | Fetch `config/sources.toml` (arXiv API, OpenAlex, web pages); raw bytes cached with URL, sha256 and time |
| `hgs find` | Domain-word AND open-word prefilter; a cheap model extracts up to 3 candidates per document (without a model, documents wait) |
| `hgs review` | Duplicate check, OpenAlex search for later resolving work, strong-model verdict and shelf |
| `hgs formalise` | Draft the record, check it with the port of Left to Solve's validator, one repair round |
| `hgs solve` | Re-run every `benchmarks/*/run.py` in the sandbox and check the interval against `claim.json` exactly; Lean-check `.lean` files |
| `hgs publish` | Write `submissions/lts/<id>.md` packets and `README_Index.md`, commit, push if `github.push = true` |
| `hgs validate` / `linkcheck` / `index` / `status` | Format check / reference URLs / master index / counts and spend |

## Human gates (by design)
- **Submitting to Left to Solve is always manual.** Their form, or a PR whose author must match `proposer`.
  Packets say whether the item is already on Left to Solve.
- **Openness is never auto-certified.** Every open record carries recency queries. Run them before you submit.
- **Spend:** a hard daily USD cap in the ledger; the run stops cleanly when it's reached.

## Status of this version (2026-12-12)
- Tested offline: 14 tests. They include parity with every real Left to Solve physics file, an end-to-end fake-LLM
  run, and the failure paths (HTTP errors, model outages, declined records).
- Run live on orch: `sync-lts`, `crawl` (210 documents), `find`, `review`, `linkcheck` (40 of 40 links ok) and `solve`
  in Docker. Both LLM roles went through the `claude` CLI; a review costs about 0.035 USD, so the 1 USD cap covers
  about 25 reviews a day.
- The CLI is called with no tools, no MCP servers and no CLAUDE.md, because prompts carry crawled text.
- Not yet run live: the OpenRouter and Anthropic API providers, Lean compilation (needs elan + Mathlib built in
  `data/lts`), the weekly systemd timer, and a `formalise` run with the current prompts.
