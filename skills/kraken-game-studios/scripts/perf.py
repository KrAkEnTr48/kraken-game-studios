#!/usr/bin/env python3
"""Summarize ordered frame durations in milliseconds, optionally comparing two captures."""
import argparse
import csv
import json
import math
import re


def positive(text):
    value = text.strip().replace(",", ".")
    if re.fullmatch(r"[+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?", value):
        number = float(value)
        if 0 < number < math.inf and math.isfinite(2000 / number):
            return number
    raise ValueError("expected a finite positive number")


def detect(header, column):
    # Test the header only. Commas in data may be decimal marks.
    matches = []
    for sep in (";", "\t", ",", "|"):
        try:
            names = [s.strip() for s in next(csv.reader([header], delimiter=sep, strict=True))]
        except csv.Error:
            continue
        if column in names:
            if not all(names) or len(set(names)) != len(names):
                raise ValueError("empty or duplicate column name")
            if len(names) == 1:
                return ";", 1, 0  # Allow a single column of unquoted decimal commas.
            matches.append((sep, len(names), names.index(column)))
    if len(matches) != 1:
        raise ValueError(f"missing or ambiguous millisecond column {column!r}")
    return matches[0]


def read_frames(path, column, warmup):
    values = []
    with open(path, encoding="utf-8-sig", newline="") as stream:
        sep, width, index = detect(stream.readline(), column)
        rows = csv.reader(stream, delimiter=sep, strict=True)
        for row in rows:
            if len(row) != width:
                raise ValueError(f"line {rows.line_num + 1} requires {width} fields")
            try:
                values.append(positive(row[index]))
            except ValueError as exc:
                raise ValueError(f"line {rows.line_num + 1}, {column!r} requires positive ms") from exc
    if len(values) <= warmup:
        raise ValueError("no samples remain after warmup")
    return values[warmup:]


def measure(path, args, budget):
    try:
        frames = read_frames(path, args.column, args.warmup)
        mean = math.fsum(frames) / len(frames)
    except (OSError, csv.Error, ValueError, OverflowError) as exc:
        raise ValueError(f"{path}: {exc}") from exc
    n = len(frames)
    misses = hitches = run = longest = 0
    for ms in frames:
        run = run + 1 if ms > budget else 0
        longest = max(longest, run)
        misses += ms > budget
        hitches += ms > 2 * budget
    frames.sort()
    return {
        "samples": n, "mean_ms": mean, "throughput_fps": 1000 / mean,
        **{f"p{p}_ms": frames[(p * n - 1) // 100] for p in (50, 95, 99)},
        "max_ms": frames[-1], "misses": misses, "miss_pct": 100 * misses / n,
        "hitches": hitches, "hitch_pct": 100 * hitches / n, "longest_miss_run": longest,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("--fps", type=positive, required=True, help="target frames per second")
    parser.add_argument("--column", default="frametime_ms", help="column in ms only (default frametime_ms)")
    parser.add_argument("--warmup", type=int, default=0, help="initial frames to exclude per capture")
    parser.add_argument("--compare", help="second CSV, deltas are second minus first")
    args = parser.parse_args()
    if args.warmup < 0 or not args.column.strip():
        parser.error("warmup must be nonnegative and column must be nonempty")
    budget = 1000 / args.fps
    result = {
        "method": {"column": args.column, "unit": "ms", "warmup_frames": args.warmup,
                   "target_fps": args.fps, "budget_ms": budget, "percentiles": "nearest rank",
                   "miss": "> budget", "hitch": "> 2 * budget"},
        "interpretation": "Capture statistics only. Compare matched runs. Short captures give unstable tails.",
    }
    try:
        first = result["input"] = measure(args.input, args, budget)
        if args.compare is not None:
            second = result["compare"] = measure(args.compare, args, budget)
            keys = ("mean_ms", "throughput_fps", "p50_ms", "p95_ms", "p99_ms", "max_ms",
                    "miss_pct", "hitch_pct", "longest_miss_run")
            result["compare_minus_input"] = {k.replace("_pct", "_pp"): second[k] - first[k] for k in keys}
        print(json.dumps(result, indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
