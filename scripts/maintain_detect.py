#!/usr/bin/env python3
"""Maintain loop detection (backlog F6): signal samples + bands -> findings, optional intakes.

Deterministic and version-controlled; it never calls a monitoring backend. Rules
(docs/iconix/templates/operations-reference.md §6): a rolling baseline (mean and standard
deviation of the previous `window` points) and the Western Electric rules
  1  one point beyond 3 sigma
  2  two of three consecutive points beyond 2 sigma on the same side
  3  four of five consecutive points beyond 1 sigma on the same side
  4  eight consecutive points on the same side of the mean
plus hard limits `min` / `max`. Only the newest point of each rule window is judged, so a
finding is about now, not history.

Usage
    python3 .claude/scripts/maintain_detect.py --samples samples.json [--bands operations/bands.json]
                                               [--write-intake] [--date YYYY-MM-DD]

    samples.json  {"<signal>": [["<iso time>", <value>], ...]}  (oldest first)
    bands.json    {"<signal>": {"window": 30, "rules": [1,2,3,4], "min": null, "max": null,
                                "owner_uc": "<PREFIX>-UC-XXX"}}  (a signal without a band uses defaults)

Output JSON
    {"findings": [{"signal", "rule", "time", "value", "mean", "sd", "owner_uc"}], "intakes": [paths]}

Exit codes: 0 ok (findings or not) · 2 IO / parse error.
"""

import argparse
import datetime
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

DEFAULT_BAND = {"window": 30, "rules": [1, 2, 3, 4], "min": None, "max": None, "owner_uc": ""}


def judge(points, band):
    """Findings for the newest point of a series of (time, value)."""
    band = dict(DEFAULT_BAND, **(band or {}))
    found = []
    if not points:
        return found
    t, v = points[-1]
    if band.get("max") is not None and v > band["max"]:
        found.append(("max", t, v, None, None))
    if band.get("min") is not None and v < band["min"]:
        found.append(("min", t, v, None, None))
    w = int(band["window"])
    if len(points) < w + 1:
        return found
    base = [p[1] for p in points[-(w + 8):-8]] if len(points) >= w + 8 else [p[1] for p in points[:w]]
    mean, sd = statistics.fmean(base), statistics.pstdev(base)
    if sd == 0:
        return found
    z = [(p[1] - mean) / sd for p in points[-8:]]
    rules = set(band.get("rules") or [])
    side = lambda xs, k: all(x > k for x in xs) or all(x < -k for x in xs)
    count_side = lambda xs, k, n: sum(1 for x in xs if x > k) >= n or sum(1 for x in xs if x < -k) >= n
    if 1 in rules and abs(z[-1]) > 3:
        found.append(("we1", t, v, mean, sd))
    if 2 in rules and len(z) >= 3 and abs(z[-1]) > 2 and count_side(z[-3:], 2, 2):
        found.append(("we2", t, v, mean, sd))
    if 3 in rules and len(z) >= 5 and abs(z[-1]) > 1 and count_side(z[-5:], 1, 4):
        found.append(("we3", t, v, mean, sd))
    if 4 in rules and len(z) >= 8 and side(z[-8:], 0):
        found.append(("we4", t, v, mean, sd))
    return found


def intake_text(signal, rows, date):
    lines = ["# Signal intake — %s" % signal, "", "- **Type:** signal", "- **Date:** %s" % date,
             "- **Source:** maintain_detect.py (operations-reference.md §6)",
             "- **Owner UC:** %s" % (rows[0]["owner_uc"] or "unknown"), "", "## What fired", "",
             "| Rule | Time | Value | Baseline mean | Baseline sd |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %s | %s | %s | %s |" % (r["rule"], r["time"], r["value"],
                                                     "-" if r["mean"] is None else round(r["mean"], 4),
                                                     "-" if r["sd"] is None else round(r["sd"], 4)))
    lines += ["", "## Triage (Product Owner)", "", "fix now (/iconix-bug) | schedule | dismiss (tune the band in bands.json)", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Detect out-of-band signals and write signal intakes.")
    parser.add_argument("--samples", required=True)
    parser.add_argument("--bands")
    parser.add_argument("--write-intake", action="store_true")
    parser.add_argument("--date")
    args = parser.parse_args(argv)
    samples = _common.read_json(args.samples)
    bands = _common.read_json(args.bands) if args.bands and os.path.isfile(args.bands) else {}
    if not isinstance(samples, dict) or not isinstance(bands, dict):
        _common.die("samples and bands must be JSON objects")
    date = args.date or datetime.date.today().isoformat()
    findings, intakes = [], []
    for signal in sorted(samples):
        try:
            points = [(str(p[0]), float(p[1])) for p in samples[signal]]
        except (TypeError, ValueError, IndexError):
            _common.die("bad samples for %s" % signal)
        band = dict(DEFAULT_BAND, **(bands.get(signal) or {}))
        rows = [{"signal": signal, "rule": r, "time": t, "value": v, "mean": m, "sd": s, "owner_uc": band["owner_uc"]}
                for r, t, v, m, s in judge(points, band)]
        findings += rows
        if rows and args.write_intake:
            os.makedirs("intake", exist_ok=True)
            path = os.path.join("intake", "%s-signal-%s.md" % (date, re.sub(r"[^A-Za-z0-9]+", "-", signal).strip("-").lower()))
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(intake_text(signal, rows, date))
            intakes.append(path.replace(os.sep, "/"))
    _common.emit({"findings": findings, "intakes": intakes})
    return _common.EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
