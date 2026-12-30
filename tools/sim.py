#!/usr/bin/env python3
"""Make each day's virtual bench, to open in Velxio (https://velxio.dev).

    python3 tools/sim.py             # writes dayNN/sim/diagram.json, and the .zip files in tmp/sim/

The circuits come from tools/breadboard.py, the same lists that draw the pictures, so a wire
moved there moves here too. Three parts of the bench aren't in Velxio, and get stand-ins:

  MB102 power module   three AA batteries, 4.5V. Not Velxio's own power supply: it earths itself,
                       so pulling the shared earth would do nothing.
  relay board          a relay, a transistor, two resistors and a light for each relay in use, on a
                       breadboard of their own. Top + is JD-VCC, top - is GND, bottom + is VCC.
  key switch           a slide switch.

The file format is Wokwi's. Velxio's importer puts every file in one folder, so the controller's
"src/" includes are flattened in the .zip. Each day's controller comes from that day's git tag.
Standard library only.
"""
import json
import os
import re
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breadboard as bb  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "tmp", "sim")
WIRED = {2: 15, 3: 21, 4: 24, 5: 23}       # each day's step with everything fitted
# What goes on the Mega: (name of the .zip, folder)
SKETCHES = {
    1: [("flasher", "day01/bench/flasher"), ("hello", "day01/bench/hello")],
    2: [("button_led", "day02/bench/button_led")],
    3: [("relay_click", "day03/bench/relay_click"), ("loom", "firmware/loom")],
    4: [("loom", "firmware/loom")],
    5: [("flasher", "day05/bench/flasher"), ("loom", "firmware/loom")],
}

P = bb.P
# Where things sit, in px. Velxio numbers a breadboard's columns from the left.
MEGA = (200, 40)
BOARDS = {"main": (200, 330), "bar": (900, 60), "relays": (200, 890), "lamp": (900, 890)}
BATTERIES = [(20, 330), (80, 330), (140, 330)]
KEY = (880, 390)
RELAYS = {1: 6, 5: 26, 6: 46}               # relay number: first of its three columns
RELAY_RAIL = {1: 6, 5: 22, 6: 39}           # and the rail holes it uses
MINUS = "\u2212"                            # a Velxio battery's minus pin is this, not a hyphen
ROWS = {r: 48 + i * P for i, r in enumerate("abcde")}
ROWS.update({r: 115.2 + i * P for i, r in enumerate("fghij")})
ROWS.update({"tn": 9.6, "tp": 19.2, "bn": 182.4, "bp": 192})
LEG = "#8a8a8a"
COLOURS = {"#35c435": "green", "#e33": "red", "#3b82f6": "blue", bb.AMBER: "orange"}
BUTTONS = {"#1f9d4d": "green", "#f2c500": "yellow", "#2467c9": "blue", "#222": "black", "#d22": "red"}
RAILS = {"top+": "tp", "top-": "tn", "bot+": "bp", "bot-": "bn"}
NAMES = {id(bb.BATT_LED): "battery-lamp", id(bb.AUX_LED): "aux2-lamp", id(bb.IGN_LED): "ignition-lamp",
         id(bb.TELL_LED): "tell-tale", id(bb.BUTTON): "AUX2"}
NAMES.update({id(b): name for b, (name, *_) in zip(bb.BAR_BUTTONS, bb.BARS)})
for _leds, _end in ((bb.FRONT_LEDS, "front"), (bb.REAR_LEDS, "rear")):
    NAMES.update({id(led): f"{_end}-{side[0].lower()}" for led, side in zip(_leds, bb.SIDES)})


def rail_hole(col):
    """Rails have holes in fives, with a gap after each five. The bench counts in columns."""
    return (col - 2) // 6 * 5 + (col - 2) % 6 + 1


def hole(place):
    """The bench's name for a hole, "bar:a29", as Velxio's: board "bar", pin "29t.a"."""
    board, name = place.split(":") if ":" in place else ("main", place)
    row, col = bb.split(name, 63 if board == "main" else 30)
    if row in RAILS:
        return board, f"{RAILS[row]}.{rail_hole(col)}"
    return board, f"{col}{'t' if row in 'abcde' else 'b'}.{row}"


def spot(board, pin):
    """Where a hole is on the canvas."""
    x, y = BOARDS[board]
    m = re.fullmatch(r"(\d+)[tb]\.([a-j])", pin)
    if m:
        return x + 14.56 + (int(m[1]) - 1) * P, y + ROWS[m[2]]
    rail, n = pin.split(".")
    return x + 33.8 + (int(n) - 1 + (int(n) - 1) // 5) * P, y + ROWS[rail]


class Sheet:
    def __init__(self):
        self.parts, self.wires = [], []

    def part(self, kind, name, x, y, **attrs):
        self.parts.append({"type": f"wokwi-{kind}", "id": name, "top": round(y, 1), "left": round(x, 1), "attrs": attrs})

    def wire(self, a, b, colour):
        self.wires.append([a, b, colour, []])

    def between(self, kind, name, a, b, pins, size, **attrs):
        """A two-legged part, drawn over the middle of its two holes with its legs as grey wires."""
        (ax, ay), (bx, by) = spot(*a), spot(*b)
        self.part(kind, name, (ax + bx - size[0]) / 2, (ay + by - size[1]) / 2, **attrs)
        for pin, (board, h) in zip(pins, (a, b)):
            self.wire(f"{name}:{pin}", f"{board}:{h}", LEG)

    def json(self):
        return json.dumps({"version": 1, "author": "mc-loom-sim", "editor": "wokwi",
                           "parts": self.parts, "connections": self.wires, "dependencies": {}},
                          indent=2, ensure_ascii=False) + "\n"


def relay_board(s, relays):
    """The relay board, made from parts. Each input is active LOW, as on the real one."""
    top = BOARDS["relays"][1]
    s.part("breadboard", "relays", *BOARDS["relays"])
    for k in relays:
        c = RELAYS[k]
        x = spot("relays", f"{c}t.a")[0]
        light, sense, base = (f"{c + i}b" for i in range(3))
        # VCC, 1k, light, IN. The Mega pulls IN LOW and the light comes on.
        s.between("resistor", f"r{k}-light", ("relays", f"bp.{RELAY_RAIL[k]}"), ("relays", f"{light}.j"),
                  ("1", "2"), (58.8, 11.3), value="1000")
        s.part("led", f"in{k}-light", x - 25, spot("relays", f"{light}.f")[1] - 46, color="red")
        s.wire(f"in{k}-light:A", f"relays:{light}.g", LEG)
        s.wire(f"in{k}-light:C", f"relays:{sense}.g", LEG)
        # IN, 1k, the transistor's base. LOW switches it on, and JD-VCC reaches the coil.
        s.part("resistor", f"r{k}-base", x + 40, spot("relays", f"{sense}.h")[1] - 5.6, value="1000")
        s.wire(f"r{k}-base:1", f"relays:{sense}.h", LEG)
        s.wire(f"r{k}-base:2", f"relays:{base}.h", LEG)
        s.part("bjt-2n3906", f"q{k}", x - 10, top - 100)
        s.wire(f"q{k}:B", f"relays:{base}.f", LEG)
        s.wire(f"q{k}:E", f"relays:tp.{RELAY_RAIL[k]}", bb.RED)
        s.part("relay", f"relay{k}", x - 10, top - 230)
        s.wire(f"q{k}:C", f"relay{k}:COIL+", bb.RED)
        s.wire(f"relay{k}:COIL-", f"relays:tn.{RELAY_RAIL[k]}", bb.BLACK)


def end(place):
    """One end of a bench wire, as a Velxio pin."""
    kind, _, name = place.partition(":")
    if kind == "mega":
        return "mega:" + {"GND": "GND.4"}.get(name, name)
    if kind == "key":                       # slid across, it joins 2 to 3
        return "key:" + {"1": "3", "2": "2"}[name]
    if kind == "relay":
        screw, pin = re.fullmatch(r"(COM|NO|NC)(\d)", name), re.fullmatch(r"IN(\d)", name)
        if screw:
            return f"relay{screw[2]}:{screw[1]}"
        if pin:
            return f"relays:{RELAYS[int(pin[1])] + 1}b.j"
        return "relays:" + {"JD-VCC": "tp.1", "GND": "tn.1", "VCC": "bp.1"}[name]
    return ":".join(hole(place))


def bench(day):
    """The whole bench at the end of a day."""
    s = Sheet()
    s.part("arduino-mega", "mega", *MEGA)
    if day == 1:
        return s
    step = bb.DAYS[day][WIRED[day]]
    places = [j for p in step["parts"] for j in p["joins"]]
    s.part("breadboard", "main", *BOARDS["main"])
    for board in ("bar", "lamp"):
        if any(j.startswith(board + ":") for j in places):
            s.part("breadboard", board, *BOARDS[board])
    for n, (x, y) in enumerate(BATTERIES, 1):
        s.part("battery-aa", f"aa{n}", x, y)
    s.wire(f"aa1:{MINUS}", "main:tn.1", bb.BLACK)
    s.wire("aa1:+", f"aa2:{MINUS}", bb.RED)
    s.wire("aa2:+", f"aa3:{MINUS}", bb.RED)
    s.wire("aa3:+", "main:tp.1", bb.RED)
    s.wire("main:tn.2", "main:bn.2", bb.BLACK)          # the power module joins the two earth rails
    relay_numbers = [k for k in RELAYS if f"relay:IN{k}" in places]
    if relay_numbers:
        relay_board(s, relay_numbers)
    if step.get("key"):
        s.part("slide-switch", "key", *KEY, value="0")
    resistors = 0
    for p in step["parts"]:
        if p["kind"] == "wire":
            s.wire(*(end(j) for j in p["joins"]), p["colour"])
            continue
        a, b = (hole(j) for j in p["joins"])
        name = NAMES.get(id(p))
        if p["kind"] == "led":
            s.between("led", name, a, b, ("A", "C"), (40, 100), color=COLOURS[p["colour"]])
        elif p["kind"] == "button":
            s.between("pushbutton-6mm", name, a, b, ("1.r", "2.l"), (28, 23), color=BUTTONS.get(p["cap"], "red"), label=name)
        else:
            resistors += 1
            s.between("resistor", f"r{resistors}", a, b, ("2", "1"), (58.8, 11.3),
                      value="10000" if p is bb.PULL_DOWN else "220")
    return s


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)


def sketch(day, folder):
    """A sketch's files, all in one folder. The controller is the one from the end of that day."""
    tag, files = f"day-{day:02d}", {}
    if folder == "firmware/loom" and git("rev-parse", "--verify", "-q", tag).returncode == 0:
        for name in git("ls-tree", "-r", "--name-only", tag, folder).stdout.split():
            files[os.path.basename(name)] = git("show", f"{tag}:{name}").stdout
    else:
        for where, _, names in os.walk(os.path.join(ROOT, folder)):
            for name in names:
                with open(os.path.join(where, name)) as f:
                    files[name] = f.read()
    return {name: text.replace('#include "src/', '#include "') for name, text in files.items()
            if name.endswith((".ino", ".h", ".cpp"))}


def path(day):
    return os.path.join(ROOT, f"day{day:02d}", "sim", "diagram.json")


def main():
    os.makedirs(OUT, exist_ok=True)
    for day, sketches in SKETCHES.items():
        diagram = bench(day).json()
        os.makedirs(os.path.dirname(path(day)), exist_ok=True)
        with open(path(day), "w") as f:
            f.write(diagram)
        for name, folder in sketches:
            target = os.path.join(OUT, f"day{day:02d}-{name}.zip")
            with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("diagram.json", diagram)
                for file, text in sorted(sketch(day, folder).items()):
                    z.writestr(file, text)
            print("made", os.path.relpath(target))


if __name__ == "__main__":
    main()
