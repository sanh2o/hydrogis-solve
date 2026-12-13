"""Sandboxed certified-interval solver and Lean checker for catalogue benchmarks and proofs."""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys
from fractions import Fraction

from .core import ROOT, Store, now


def _frac(s: str) -> Fraction:
    if not isinstance(s, str):
        raise ValueError("endpoints must be strings (floats are refused)")
    return Fraction(s)


def run_sandboxed(cfg, folder: pathlib.Path, args: list[str]) -> tuple[int, str, str]:
    """Run folder/run.py with Left to Solve's limits. Docker (no network, 1 CPU, 2 GB) when available."""
    t, mem = cfg["solve"]["timeout_s"], cfg["solve"]["mem_mb"]
    want = cfg["solve"]["use_docker"]
    docker = shutil.which("docker") and want in ("auto", True, "true") and \
        subprocess.run(["docker", "info"], capture_output=True).returncode == 0
    if docker:
        cmd = ["docker", "run", "--rm", "--network", "none", "--cpus", "1", "--memory", f"{mem}m",
               "-v", f"{folder.resolve()}:/w:ro", "-w", "/w", cfg["solve"]["image"],
               "timeout", str(t), "python3", "run.py", *args]  # inside: killing the client leaves the container running
        env = None
    else:
        cmd = [sys.executable, "-I", "run.py", *args]
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}  # no proxy variables: best-effort, not true isolation
        if shutil.which("unshare") and subprocess.run(["unshare", "-rn", "true"], capture_output=True).returncode == 0:
            cmd = ["unshare", "-rn"] + cmd

    def limits():
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (mem * 2**20, mem * 2**20))
        resource.setrlimit(resource.RLIMIT_CPU, (t, t))
    p = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=t + 30, env=env,
                       preexec_fn=None if docker else limits)
    return p.returncode, p.stdout, ("docker" if docker else "rlimit") + ": " + p.stderr[-1500:]


def check_certified(folder: pathlib.Path, stdout: str) -> dict:
    claim = json.loads((folder / "claim.json").read_text())["interval"]
    lines = [ln for ln in stdout.strip().splitlines() if ln.strip()]
    run = json.loads(lines[-1])["interval"]
    clo, chi, rlo, rhi = map(_frac, (*claim, *run))
    ok = clo <= rlo <= rhi <= chi
    return {"ok": ok, "claim": claim, "run": run, "verdict": "reproducible" if ok else "mismatch",
            "width": str(rhi - rlo)}


def lean_check(cfg, lean_file: pathlib.Path) -> dict:
    src = lean_file.read_text()
    bad = [w for w in ("sorry", "admit", "native_decide") if re.search(rf"\b{w}\b", src)]
    if re.search(r"^\s*axiom\b", src, re.M):
        bad.append("axiom")
    if bad:
        return {"ok": False, "verdict": "forbidden: " + ", ".join(bad)}
    lts = ROOT / cfg["lts"]["local_dir"]
    if not shutil.which("lake") or not (lts / "lakefile.toml").exists() and not (lts / "lakefile.lean").exists():
        return {"ok": None, "verdict": "lean-unavailable (install elan + build Mathlib in data/lts to enable)"}
    p = subprocess.run(["lake", "env", "lean", str(lean_file.resolve())], cwd=lts, capture_output=True, text=True,
                       timeout=1800)
    return {"ok": p.returncode == 0, "verdict": "compiles" if p.returncode == 0 else p.stdout[-1500:]}


def solve(cfg, store: Store) -> list[dict]:
    out = []
    for folder in sorted((ROOT / cfg["project"]["catalogue_dir"] / "benchmarks").glob("*/")):
        if not (folder / "run.py").exists() or not (folder / "claim.json").exists():
            continue
        args = (folder / "args.txt").read_text().split() if (folder / "args.txt").exists() else []
        code, so, se = run_sandboxed(cfg, folder, args)
        res = {"benchmark": folder.name, "exit": code, "sandbox": se.split(":", 1)[0], "at": now()}
        res |= check_certified(folder, so) if code == 0 else {"ok": False, "verdict": "run failed", "stderr": se}
        (folder / "result.json").write_text(json.dumps(res, indent=2) + "\n")
        store.event(f"benchmark:{folder.name}", "solved", res["verdict"])
        out.append(res)
    for lf in sorted((ROOT / cfg["project"]["catalogue_dir"]).glob("**/*.lean")):
        res = lean_check(cfg, lf)
        store.event(f"lean:{lf.name}", "lean", res["verdict"])
        out.append({"lean": str(lf.relative_to(ROOT))} | res)
    return out
