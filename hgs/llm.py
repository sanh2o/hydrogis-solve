"""Thin LLM clients. Two roles:
  grunt  -> cheap model (OpenRouter, e.g. DeepSeek): extraction, first drafts
  review -> strong model (Claude via CLI or API): openness verdicts, final formal statements

Every call must return one JSON object; the prompt files in config/prompts say so. Spend is logged in the ledger and a
daily USD cap stops the run (prices are rough per-million-token figures in PRICES; edit them as rates change).
"""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import urllib.request

from .core import ROOT, env

PRICES = {  # USD per 1M tokens (input, output): rough, edit freely
    "deepseek/deepseek-chat": (0.3, 1.2),
    "deepseek/deepseek-v4-flash": (0.09, 0.18),
    "deepseek/deepseek-v4.1-flash": (0.05, 0.48),
    "deepseek/deepseek-v4.1-flash-1017": (0.15, 0.60),
    "claude-opus-5-5": (5.0, 25.0),
    "claude-sonnet-5-5": (3.0, 15.0),
}


# Prompts carry crawled text, so the CLI runs as a plain text model: no tools, no MCP servers, no CLAUDE.md or hooks.
CLAUDE_CLI_FLAGS = ["-p", "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
                    "--output-format", "json"]


class BudgetExceeded(RuntimeError):
    pass


def prompt(name: str, **vars) -> str:
    text = (ROOT / "config" / "prompts" / f"{name}.md").read_text()
    for k, v in vars.items():
        text = text.replace("{{" + k + "}}", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1))
    return text


def _json_from(text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    s = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(s)


def _post(url, headers, payload, timeout=180):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def call(cfg, store, role: str, purpose: str, text: str) -> dict:
    provider = cfg["llm"][f"{role}_provider"]
    model = cfg["llm"][f"{role}_model"]
    if provider != "fake" and store.spend_today() >= cfg["llm"]["daily_usd_cap"]:
        raise BudgetExceeded(f"daily cap {cfg['llm']['daily_usd_cap']} USD reached")
    if provider in ("openrouter", "anthropic") and model not in PRICES:
        raise RuntimeError(f"no price for {model} in hgs/llm.py PRICES: the daily cap could not count it")
    tin = tout = 0
    usd = None
    if provider == "fake":  # tests: canned answers in tests/fixtures/llm/<purpose>.json
        out = (ROOT / "tests" / "fixtures" / "llm" / f"{purpose}.json").read_text()
    elif provider == "openrouter":
        key = env("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("OPENROUTER_API_KEY not set (.env or environment)")
        r = _post("https://openrouter.ai/api/v1/chat/completions",
                  {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                  {"model": model, "messages": [{"role": "user", "content": text}], "temperature": 0.1,
                   "response_format": {"type": "json_object"}})
        out = r["choices"][0]["message"]["content"]
        tin, tout = r.get("usage", {}).get("prompt_tokens", 0), r.get("usage", {}).get("completion_tokens", 0)
    elif provider == "anthropic":
        key = env("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY not set (.env or environment)")
        r = _post("https://api.anthropic.com/v1/messages",
                  {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                  {"model": model, "max_tokens": 4000, "messages": [{"role": "user", "content": text}]})
        out = "".join(b.get("text", "") for b in r["content"])
        tin, tout = r["usage"]["input_tokens"], r["usage"]["output_tokens"]
    elif provider == "claude-cli":  # uses the Claude Code login already on the server; no API key needed
        exe = shutil.which("claude")
        if not exe:
            raise RuntimeError("claude CLI not found on PATH")
        with tempfile.TemporaryDirectory() as empty:
            p = subprocess.run([exe, *CLAUDE_CLI_FLAGS, "--model", model], input=text, capture_output=True,
                               text=True, timeout=900, cwd=empty)
        if p.returncode:
            raise RuntimeError(f"claude exit {p.returncode}: {(p.stderr or p.stdout)[-2000:]}")
        j = json.loads(p.stdout)
        out = j.get("result", "")
        u = j.get("usage", {})  # input_tokens leaves out cached input, so take the CLI's own cost figure
        tin = sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        tout, usd = u.get("output_tokens", 0), j.get("total_cost_usd")
    else:
        raise ValueError(f"unknown provider {provider}")
    if usd is None:
        pin, pout = PRICES.get(model, (0.0, 0.0))
        usd = (tin * pin + tout * pout) / 1e6
    store.log_spend(provider, model, purpose, tin, tout, usd)
    return _json_from(out)


def available(cfg, role) -> bool:
    p = cfg["llm"][f"{role}_provider"]
    return {"fake": True, "openrouter": bool(env("OPENROUTER_API_KEY")), "anthropic": bool(env("ANTHROPIC_API_KEY")),
            "claude-cli": bool(shutil.which("claude"))}.get(p, False)
