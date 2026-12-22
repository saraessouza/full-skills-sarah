#!/usr/bin/env python3
"""Compare two transparent CCPM buffer sizing heuristics."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path", type=Path, help="CSV with task,safe,aggressive columns")
    args = parser.parse_args()

    with args.csv_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or not {"task", "safe", "aggressive"}.issubset(rows[0]):
        raise SystemExit("CSV must contain task,safe,aggressive columns")

    aggressive_total = 0.0
    safety_deltas = []
    for row in rows:
        safe = float(row["safe"])
        aggressive = float(row["aggressive"])
        if safe < 0 or aggressive < 0 or aggressive > safe:
            raise SystemExit("Require 0 <= aggressive <= safe for every task")
        aggressive_total += aggressive
        safety_deltas.append(safe - aggressive)

    half_chain = 0.5 * aggressive_total
    rss = math.sqrt(sum(delta * delta for delta in safety_deltas))
    print(f"Aggressive chain duration: {aggressive_total:.2f}")
    print(f"50% of aggressive chain heuristic: {half_chain:.2f}")
    print(f"Root-sum-of-squares safety heuristic: {rss:.2f}")
    print("Calibrate the selected method with historical variation and project risk.")


if __name__ == "__main__":
    main()
