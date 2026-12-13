#!/usr/bin/env bash
# One-time setup on orch (Ubuntu). Stdlib-only Python; this script only checks tools and prepares folders.
set -euo pipefail
cd "$(dirname "$0")/.."
py=$(command -v python3); ver=$($py -c 'import sys;print(sys.version_info>=(3,10))')
[ "$ver" = "True" ] || { echo "Python 3.10+ needed"; exit 1; }
mkdir -p data submissions/lts
[ -f config/config.toml ] || cp config/config.example.toml config/config.toml
for t in git docker claude gh lake; do
  if command -v $t >/dev/null; then echo "found  $t"; else echo "missing $t"; fi
done
echo
echo "docker : needed for true sandbox isolation (otherwise rlimits + unshare)."
echo "         install: sudo apt install docker.io && sudo usermod -aG docker \$USER; docker pull python:3.12-slim"
echo "claude : review model via your Claude Code login (review_provider = claude-cli)."
echo "lake   : optional Lean checks. curl https://elan.lean-lang.org/elan-init.sh -sSf | sh; then in data/lts: lake exe cache get"
echo
python3 -m unittest tests.test_all
python3 -m hgs sync-lts
echo "Next: edit config/config.toml (github.login, http.mailto), put OPENROUTER_API_KEY in .env, then: python3 -m hgs run"
