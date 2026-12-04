"""Rewrite measured-number blocks in Markdown from reports/*.json.

Markers look like:

    <!-- AUTO:benchmark -->
    ...generated text...
    <!-- /AUTO -->

Numbers are never typed by hand: every value comes from a committed report. Run with
``--check`` in CI to fail when a document is stale.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
PATTERN = re.compile(r"<!-- AUTO:(?P<name>[\w-]+) -->.*?<!-- /AUTO -->", re.S)


def _report(name: str) -> dict:
    path = REPORTS / name
    if not path.exists():
        raise SystemExit(f"missing {path}: run the command that generates it first")
    return json.loads(path.read_text())


def _git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # noqa: BLE001 - docs still render outside a git checkout
        return "unknown"


def _ram_gib() -> str:
    try:
        import psutil
        return f"{psutil.virtual_memory().total / 1024 ** 3:.1f} GiB"
    except Exception:  # noqa: BLE001 - psutil is optional
        return "RAM unknown"


def hardware() -> str:
    cpu = platform.processor() or platform.uname().processor or platform.machine() or "CPU unknown"
    return f"{cpu}, {os.cpu_count() or '?'} cores, {_ram_gib()}"


def _stamp() -> str:
    return f"{time.strftime('%Y-%m-%d', time.gmtime())}, {hardware()}"


def benchmark() -> str:
    b = _report("benchmark.json")
    lat = b["single_event_latency_ms"]
    http = b["http_ingest"]
    batch = b.get("throughput_events_per_s_by_batch", {})
    b1000 = batch.get("1000")
    b1000_text = f"; batched (1000) {b1000:,.0f} events/s" if b1000 is not None else ""
    return (
        f"Measured ({_stamp()}): in-process single-event p50 {lat['p50']:.0f} ms, "
        f"p95 {lat['p95']:.0f} ms, p99 {lat['p99']:.0f} ms; single-worker HTTP ingest "
        f"{http['events_per_s']:,.0f} events/s{b1000_text}. Simulated traffic; "
        f"source `reports/benchmark.json`."
    )


def evaluation() -> str:
    m = _report("metrics.json")
    ensemble = m["model_level"]["ensemble(mlp+hgb)"]
    system = m["system"]["overall"]
    return (
        f"Measured ({_stamp()}) on {m['test_rows']:,} held-out simulated rows "
        f"(model `{m['model_version']}`): ensemble PR-AUC {ensemble['pr_auc']:.4f}, "
        f"F1 {ensemble['f1']:.4f}; full-system flag precision {system['flag_precision']:.4f}, "
        f"recall {system['flag_recall']:.4f}, FPR {system['flag_fpr']:.4f}. "
        f"Source `reports/metrics.json`."
    )


BUILDERS = {"benchmark": benchmark, "evaluation": evaluation}


def _replace(path: Path, check: bool) -> bool:
    text = path.read_text(encoding="utf-8")
    changed = False

    def repl(match: re.Match) -> str:
        nonlocal changed
        name = match.group("name")
        builder = BUILDERS.get(name)
        if builder is None:
            raise SystemExit(f"{path.name}: unknown AUTO block '{name}'")
        block = f"<!-- AUTO:{name} -->\n{builder()}\n<!-- /AUTO -->"
        changed = changed or block != match.group(0)
        return block

    updated = PATTERN.sub(repl, text)
    if changed and not check:
        path.write_text(updated, encoding="utf-8")
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if any document is out of date")
    args = ap.parse_args()
    paths = sorted(list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")))
    stale = [p for p in paths if _replace(p, args.check)]
    for p in stale:
        print(f"{'stale' if args.check else 'updated'}: {p.relative_to(ROOT)}")
    if args.check and stale:
        print("run: python scripts/update_doc_numbers.py", file=sys.stderr)
        return 1
    if not stale:
        print("all measured-number blocks are current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
