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


SUPPORTED = ("connectors", "cables", "connections", "options", "metadata")


def _pins(part):
    """A connector's (pins, pinlabels), numbering pins 1..n when only labels are given."""
    labels = list(part.get("pinlabels", []))
    pins = list(part.get("pins", range(1, len(labels) + 1)))
    return pins, labels


def merge_days(days, numbers=None):
    """Merge day files (parsed YAML dicts, in order) into one WireViz document.

    numbers are the real day numbers, for error messages (default 1..N).
    Parts first seen on the last day get bgcolor HIGHLIGHT.

    A connector named again on a later day may add pins: it must give `pins`
    (the real pin numbers or names) with matching `pinlabels`, and connections
    refer to those pins, never to positions. Re-using a pin with the same
    label is fine; a different label, a changed setting, a second definition
    of a cable or an unsupported top-level key is a ValueError, so nothing is
    dropped silently. The inputs are never changed.
    """
    numbers = list(numbers) if numbers is not None else list(range(1, len(days) + 1))
    merged = {"connectors": {}, "cables": {}, "connections": []}
    first_seen = {}      # ("connectors"|"cables", name) -> day number
    pin_day = {}         # (connector, pin) -> day the pin was first given

    for number, day in zip(numbers, days):
        for key in day:
            if key not in SUPPORTED:
                raise ValueError(f"day {number}: top-level key '{key}' isn't supported by tools/wiring.py")
        for key in ("options", "metadata"):
            if key in day and key not in merged:
                merged[key] = copy.deepcopy(day[key])

        for name, part in (day.get("connectors") or {}).items():
            existing = merged["connectors"].get(name)
            if existing is None:
                new = copy.deepcopy(part)
                if "pinlabels" in new:
                    new["pins"], new["pinlabels"] = _pins(new)
                    for pin in new["pins"]:
                        pin_day[(name, pin)] = number
                merged["connectors"][name] = new
                first_seen[("connectors", name)] = number
                continue

            if "pinlabels" in part or "pins" in part:
                if "pins" not in part or len(part["pins"]) != len(part.get("pinlabels", [])):
                    raise ValueError(
                        f"day {number}: connector {name} is from day {first_seen[('connectors', name)]}, "
                        "so adding to it needs pins and pinlabels of the same length")
                for pin, label in zip(part["pins"], part["pinlabels"]):
                    if pin in existing["pins"]:
                        old = existing["pinlabels"][existing["pins"].index(pin)]
                        if old != label:
                            raise ValueError(
                                f"connector {name} pin {pin} is '{old}' on day {pin_day[(name, pin)]} "
                                f"and '{label}' on day {number}")
                    else:
                        existing["pins"].append(pin)
                        existing["pinlabels"].append(label)
                        pin_day[(name, pin)] = number
            for k, v in part.items():
                if k in ("pins", "pinlabels"):
                    continue
                if k in existing and existing[k] != v:
                    raise ValueError(
                        f"connector {name}: {k} is '{existing[k]}' on day {first_seen[('connectors', name)]} "
                        f"and '{v}' on day {number}")
                existing.setdefault(k, copy.deepcopy(v))

        for name, part in (day.get("cables") or {}).items():
            if name in merged["cables"]:
                raise ValueError(
                    f"cable {name} is defined on day {first_seen[('cables', name)]} and day {number}")
            merged["cables"][name] = copy.deepcopy(part)
            first_seen[("cables", name)] = number

        merged["connections"].extend(copy.deepcopy(day.get("connections") or []))

    last = numbers[-1] if numbers else None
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
    doc = merge_days(days, [n for n, _ in files])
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
