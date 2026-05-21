#!/usr/bin/env python3
"""
compare_performance.py – Compare Standalone vs Docker query performance
=======================================================================
Run AFTER executing:
  python run_queries.py --mode standalone
  python run_queries.py --mode docker

This script reads results_standalone.json and results_docker.json and
prints a side-by-side performance comparison table.
"""

import json
import os
import sys
from tabulate import tabulate

FILES = {
    "standalone": "results_standalone.json",
    "docker":     "results_docker.json",
}


def load(mode: str) -> dict:
    path = FILES[mode]
    if not os.path.exists(path):
        print(f"[ERR] {path} not found.")
        print(f"      Run:  python run_queries.py --mode {mode}  first.")
        sys.exit(1)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main() -> None:
    sa = load("standalone")
    dk = load("docker")

    print("\n" + "=" * 72)
    print("  PERFORMANCE COMPARISON — Stand-alone  vs  Docker Container")
    print("=" * 72)

    # ── Timing table ──────────────────────────────────────────────────────────
    timing_rows = []
    for q_id in sa:
        sa_ms  = sa[q_id]["elapsed_ms"]
        dk_ms  = dk[q_id]["elapsed_ms"]
        diff   = dk_ms - sa_ms
        faster = "Standalone" if sa_ms <= dk_ms else "Docker"
        timing_rows.append([
            q_id,
            sa[q_id]["name"],
            f"{sa_ms:.2f}",
            f"{dk_ms:.2f}",
            f"{abs(diff):.2f}",
            faster,
        ])

    print("\n  Query Execution Times (milliseconds)\n")
    print(tabulate(
        timing_rows,
        headers=["ID", "Query Name", "Standalone (ms)", "Docker (ms)",
                 "Difference (ms)", "Faster"],
        tablefmt="rounded_outline",
    ))

    # ── Consistency check ─────────────────────────────────────────────────────
    print("\n  Result Consistency Check\n")
    consistency_rows = []
    for q_id in sa:
        sa_count = sa[q_id]["row_count"]
        dk_count = dk[q_id]["row_count"]
        match    = "✓ Match" if sa_count == dk_count else "✗ Mismatch"
        consistency_rows.append([q_id, sa_count, dk_count, match])

    print(tabulate(
        consistency_rows,
        headers=["ID", "Standalone Rows", "Docker Rows", "Consistent?"],
        tablefmt="rounded_outline",
    ))

    # ── Summary ───────────────────────────────────────────────────────────────
    sa_total = sum(sa[q]["elapsed_ms"] for q in sa)
    dk_total = sum(dk[q]["elapsed_ms"] for q in dk)
    winner   = "Stand-alone" if sa_total <= dk_total else "Docker"

    print(f"\n  Total execution time — Standalone : {sa_total:.2f} ms")
    print(f"  Total execution time — Docker     : {dk_total:.2f} ms")
    print(f"  Overall faster implementation     : {winner}")
    print()
    print("  Note: Timing differences of < 100 ms are generally negligible")
    print("  for localhost deployments. Network latency and system load")
    print("  are the primary variables affecting real-world performance.")
    print("=" * 72)


if __name__ == "__main__":
    main()
