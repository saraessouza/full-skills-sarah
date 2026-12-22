#!/usr/bin/env python3
"""Simulate price changes with a transparent linear elasticity assumption."""

from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--price", type=float, required=True)
    parser.add_argument("--unit-cost", type=float, required=True)
    parser.add_argument("--fixed-cost", type=float, required=True)
    parser.add_argument("--volume", type=float, required=True)
    parser.add_argument("--elasticity", type=float, required=True)
    parser.add_argument("--changes", default="-0.10,0,0.10", help="Comma-separated decimal price changes")
    args = parser.parse_args()

    if min(args.price, args.unit_cost, args.fixed_cost, args.volume) < 0:
        raise SystemExit("financial inputs must be non-negative")

    print("| Price change | Price | Volume | Revenue | Contribution | Operating profit |")
    print("|---:|---:|---:|---:|---:|---:|")
    for raw in args.changes.split(","):
        change = float(raw.strip())
        price = args.price * (1 + change)
        volume = max(0.0, args.volume * (1 + args.elasticity * change))
        revenue = price * volume
        contribution = (price - args.unit_cost) * volume
        profit = contribution - args.fixed_cost
        print(f"| {change:.1%} | {price:,.2f} | {volume:,.2f} | {revenue:,.2f} | {contribution:,.2f} | {profit:,.2f} |")


if __name__ == "__main__":
    main()
