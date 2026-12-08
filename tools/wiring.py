#!/usr/bin/env python3
"""Draw the loom as it grows: cumulative WireViz diagrams, one per day.

Each docs/wiring/dayNN.yaml holds only what that day adds: new connectors,
cables and connections. This script stacks day 1..N into one WireViz document,
colours the parts that are new on day N, and renders docs/wiring/dayNN.svg/.png.

    python tools/wiring.py            # draw every day
    python tools/wiring.py --day 3    # draw day 3 only

merge_days() uses only the standard library, so the tests run anywhere.
Drawing needs PyYAML and wireviz, which `make venv` installs into .venv.
"""
import argparse
import copy
import glob
import os
import re
import subprocess
import sys
import tempfile

HIGHLIGHT = "#FFFFAA"   # pale yellow: "new today"

WIRING_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "wiring")


def merge_days(days):
    """Merge day 1..N (parsed YAML dicts) into one WireViz document.

    Parts first seen on the last day get bgcolor HIGHLIGHT. A connector seen
    again later gains any new pinlabels; a cable may only be defined once.
    The inputs are never changed.
    """
    merged = {"connectors": {}, "cables": {}, "connections": []}
    first_seen = {}   # ("connectors"|"cables", name) -> day number
    last = len(days)

    for number, day in enumerate(days, start=1):
        for key in ("options", "metadata"):
            if key in day and key not in merged:
                merged[key] = copy.deepcopy(day[key])

        for name, part in (day.get("connectors") or {}).items():
            existing = merged["connectors"].get(name)
            if existing is None:
                merged["connectors"][name] = copy.deepcopy(part)
                first_seen[("connectors", name)] = number
                continue
            labels = existing.setdefault("pinlabels", [])
            for label in part.get("pinlabels", []):
                if label not in labels:
                    labels.append(label)
            for k, v in part.items():
                if k != "pinlabels":
                    existing.setdefault(k, copy.deepcopy(v))

        for name, part in (day.get("cables") or {}).items():
            if name in merged["cables"]:
                raise ValueError(
                    f"cable {name} is defined on day {first_seen[('cables', name)]} and day {number}")
            merged["cables"][name] = copy.deepcopy(part)
            first_seen[("cables", name)] = number

        merged["connections"].extend(copy.deepcopy(day.get("connections") or []))

    for (section, name), number in first_seen.items():
        if number == last:
            merged[section][name]["bgcolor"] = HIGHLIGHT
    return merged


def day_files():
    """docs/wiring/dayNN.yaml files, as (number, path), in day order."""
    found = []
    for path in glob.glob(os.path.join(WIRING_DIR, "day*.yaml")):
        m = re.fullmatch(r"day(\d+)\.yaml", os.path.basename(path))
        if m:
            found.append((int(m.group(1)), path))
    return sorted(found)


def render(number, files):
    import yaml   # from .venv; see `make venv`

    days = []
    for _, path in files:
        with open(path) as f:
            days.append(yaml.safe_load(f) or {})
    doc = merge_days(days)
    name = f"day{number:02d}"
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as tmp:
        yaml.safe_dump(doc, tmp, sort_keys=False)
    try:
        wireviz = os.path.join(os.path.dirname(sys.executable), "wireviz")
        subprocess.run([wireviz, "-f", "sp", "-o", WIRING_DIR, "-O", name, tmp.name], check=True)
    finally:
        os.unlink(tmp.name)
    print(f"drew {name}: days 1–{number}, day {number} highlighted")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--day", type=int, help="draw only this day (default: every day)")
    args = parser.parse_args(argv)

    files = day_files()
    if not files:
        sys.exit(f"no dayNN.yaml files in {WIRING_DIR}")
    numbers = [n for n, _ in files]
    if args.day is not None and args.day not in numbers:
        sys.exit(f"no day{args.day:02d}.yaml; have days {numbers}")
    for i, (number, _) in enumerate(files):
        if args.day is None or number == args.day:
            render(number, files[: i + 1])


if __name__ == "__main__":
    main()
