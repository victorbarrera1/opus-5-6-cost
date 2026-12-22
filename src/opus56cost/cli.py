"""Command line for opus-5-6-cost."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .model import PRICES, Workload, compare, recommend_ttl

LABELS = {"none": "No cache", "5m": "5-minute cache", "1h": "1-hour cache"}
SOURCES = json.loads((Path(__file__).with_name("sources.json")).read_text(encoding="utf-8"))


def money(value: float) -> str:
    return f"${value:,.2f}" if value >= 1 else f"${value:,.4f}"


def _prices(_: argparse.Namespace) -> int:
    print("Claude Opus 5.6, USD per million tokens")
    for key, value in PRICES.items():
        print(f"  {key:<16} ${value:.2f}")
    print("  batch            50% of every price above")
    print("  inference_geo us 1.1x every price above")
    print(f"Source: {SOURCES['prices']}")
    return 0


def _estimate(args: argparse.Namespace) -> int:
    work = Workload(
        prefix=args.prefix,
        turn_input=args.input,
        turn_output=args.output,
        turns=args.turns,
        conversations=args.conversations,
        tools=args.tools,
    )
    rows = compare(work, args.hit_rate, args.batch, args.us, args.hit_rate_1h)
    base = rows["none"]["total"]
    if args.json:
        data = {k: {"per_conversation": v["per_conversation"], "total": v["total"]} for k, v in rows.items()}
        print(json.dumps(data, indent=2))
        return 0
    mode = ", batch" if args.batch else ""
    mode += ", US inference" if args.us else ""
    rates = f"hit rate {args.hit_rate:.0%}"
    if args.hit_rate_1h is not None:
        rates += f" (1-hour: {args.hit_rate_1h:.0%})"
    print(f"{args.conversations:,} conversation(s) x {args.turns} turn(s), {rates}{mode}")
    print(f"{'':<16}{'per conversation':>18}{'total':>14}{'vs no cache':>14}")
    for key, row in rows.items():
        change = "" if key == "none" else f"{(row['total'] - base) / base:+.0%}" if base else ""
        print(f"{LABELS[key]:<16}{money(row['per_conversation']):>18}{money(row['total']):>14}{change:>14}")
    best = min(rows, key=lambda k: rows[k]["total"])
    print(f"Cheapest: {LABELS[best]}. Output is {money(rows[best]['detail'].output)} of each conversation.")
    if args.mid_gaps is not None:
        _, why = recommend_ttl(args.mid_gaps, args.long_gaps or 0.0)
        print(f"Anthropic's gap table: {why}")
    print("Measure output_tokens on real runs: thinking counts as output and depends on effort.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="opus-5-6-cost", description="Price a Claude Opus 5.6 workload.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prices", help="show the price table and its source").set_defaults(func=_prices)
    est = sub.add_parser("estimate", help="compare no cache, 5-minute and 1-hour cache")
    est.add_argument(
        "--prefix", type=int, required=True, help="stable tokens: system prompt, tools, documents"
    )
    est.add_argument("--input", type=int, required=True, help="new input tokens per turn")
    est.add_argument("--output", type=int, required=True, help="output tokens per turn, thinking included")
    est.add_argument("--turns", type=int, default=1)
    est.add_argument("--conversations", type=int, default=1)
    est.add_argument("--hit-rate", type=float, default=1.0, help="share of turns that find the cache (0-1)")
    est.add_argument("--hit-rate-1h", type=float, help="hit rate with the 1-hour cache, if different")
    est.add_argument("--tools", action="store_true", help="add the 285-token tool-use system prompt")
    est.add_argument("--batch", action="store_true", help="Message Batches API (50%% off)")
    est.add_argument("--us", action="store_true", help='inference_geo "us" (1.1x)')
    est.add_argument("--mid-gaps", type=float, help="share of gaps between 5 minutes and an hour")
    est.add_argument("--long-gaps", type=float, help="share of pauses over 5 minutes that pass an hour")
    est.add_argument("--json", action="store_true")
    est.set_defaults(func=_estimate)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
