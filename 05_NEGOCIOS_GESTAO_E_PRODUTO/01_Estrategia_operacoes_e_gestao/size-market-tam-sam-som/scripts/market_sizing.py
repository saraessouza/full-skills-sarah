#!/usr/bin/env python3
"""Create transparent bottom-up TAM, SAM and SOM scenarios."""

from __future__ import annotations

import argparse


def pct(value: str) -> float:
    number = float(value)
    if not 0 <= number <= 1:
        raise argparse.ArgumentTypeError("shares must be between 0 and 1")
    return number


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--units", type=float, required=True)
    parser.add_argument("--frequency", type=float, required=True)
    parser.add_argument("--ticket", type=float, required=True)
    parser.add_argument("--sam-share", type=pct, required=True)
    parser.add_argument("--som-share", type=pct, required=True)
    parser.add_argument("--low-factor", type=float, default=0.8)
    parser.add_argument("--high-factor", type=float, default=1.2)
    args = parser.parse_args()

    if min(args.units, args.frequency, args.ticket, args.low_factor, args.high_factor) < 0:
        raise SystemExit("inputs must be non-negative")
    tam = args.units * args.frequency * args.ticket
    sam = tam * args.sam_share
    som = sam * args.som_share

    print("| Scenario | TAM | SAM | SOM |")
    print("|---|---:|---:|---:|")
    for name, factor in (("Low", args.low_factor), ("Base", 1.0), ("High", args.high_factor)):
        print(f"| {name} | {tam * factor:,.2f} | {sam * factor:,.2f} | {som * factor:,.2f} |")


if __name__ == "__main__":
    main()
