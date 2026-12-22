#!/usr/bin/env python3
"""Calculate stage conversions and losses from a simple funnel CSV."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path", type=Path, help="CSV with stage,count columns in flow order")
    args = parser.parse_args()

    with args.csv_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or not {"stage", "count"}.issubset(rows[0]):
        raise SystemExit("CSV must contain stage,count columns")

    parsed: list[tuple[str, float]] = []
    for row in rows:
        count = float(row["count"])
        if count < 0:
            raise SystemExit("Counts must be non-negative")
        parsed.append((row["stage"].strip(), count))

    print("| Stage | Count | Conversion from previous | Loss |")
    print("|---|---:|---:|---:|")
    previous = None
    for stage, count in parsed:
        if previous is None:
            conversion = "-"
            loss = "-"
        else:
            conversion = "n/a" if previous == 0 else f"{count / previous:.2%}"
            loss = f"{previous - count:,.2f}"
        print(f"| {stage} | {count:,.2f} | {conversion} | {loss} |")
        previous = count


if __name__ == "__main__":
    main()
