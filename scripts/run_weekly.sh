#!/usr/bin/env bash
# Called by systemd/hgs.service. Logs to data/runs/<date>.log
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH"  # systemd's PATH lacks the claude CLI
mkdir -p data/runs
log="data/runs/$(date -u +%Y-%m-%d).log"
{ python3 -m hgs sync-lts; python3 -m hgs run; python3 -m hgs status; } >>"$log" 2>&1
