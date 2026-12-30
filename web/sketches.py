#!/usr/bin/env python3
"""Compile the sketches that the simulated Mega runs, into web/player/sketches/.

    python3 web/sketches.py      # needs arduino-cli and the AVR core, as Day 1 installs them

The controller grows a module a day, so each day's comes from that day's git tag. The tests
say when a sketch has changed and this wants running again.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web/player/sketches"
BOARD = "arduino:avr:mega:cpu=atmega2560"
SKETCHES = [(1, "day01/bench/flasher"), (1, "day01/bench/hello"), (2, "day02/bench/button_led"),
            (3, "day03/bench/relay_click"), (3, "firmware/loom"), (4, "day04/bench/bounce"), (4, "firmware/loom"),
            (5, "day05/bench/flasher"), (5, "firmware/loom")]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def name_of(day, folder):
    return f"day{day:02d}-{Path(folder).name}"


def source(day, folder):
    """The sketch's files: {path in the folder: bytes}. None if the day isn't tagged here."""
    if folder != "firmware/loom":
        return {str(p.relative_to(ROOT / folder)): p.read_bytes() for p in sorted((ROOT / folder).rglob("*")) if p.is_file()}
    tag = f"day-{day:02d}"
    listed = git("ls-tree", "-r", "--name-only", tag, folder)
    if listed.returncode:
        return None
    return {n[len(folder) + 1:]: git("show", f"{tag}:{n}").stdout for n in sorted(listed.stdout.decode().split())}


def digest(files):
    h = hashlib.sha256()
    for name, body in sorted(files.items()):
        h.update(f"{name}\0{len(body)}\0".encode() + body)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = {}
    for day, folder in SKETCHES:
        name, files = name_of(day, folder), source(day, folder)
        if files is None:
            sys.exit(f"No tag day-{day:02d} here. Run: git fetch --tags")
        with tempfile.TemporaryDirectory() as tmp:
            sketch = Path(tmp) / Path(folder).name
            for file, body in files.items():
                (sketch / file).parent.mkdir(parents=True, exist_ok=True)
                (sketch / file).write_bytes(body)
            subprocess.run(["arduino-cli", "compile", "--fqbn", BOARD, "--output-dir", f"{tmp}/out", str(sketch)], check=True, stdout=subprocess.DEVNULL)
            (OUT / f"{name}.hex").write_bytes((Path(tmp) / f"out/{sketch.name}.ino.hex").read_bytes())
        if folder == "firmware/loom":         # the page shows that day's, not today's
            (OUT / f"{name}.ino").write_bytes(files["loom.ino"])
        made[name] = digest(files)
        print("compiled", name)
    (OUT / "sources.json").write_text(json.dumps(made, indent=2) + "\n")


if __name__ == "__main__":
    main()
