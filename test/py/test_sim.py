"""Follow the wires in the virtual benches (dayNN/sim/diagram.json): would the right lamps light?

This is current finding a way round, not a real circuit solver, and it doesn't run the sketches.
The tests say what the Mega's pins are doing. Velxio does both of those for real.
"""
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import sim  # noqa: E402

PIN_MAP = os.path.join(sim.ROOT, "docs", "wiring", "pin-map.md")
RELAY_PINS = {1: "40", 5: "44", 6: "45"}
LAST = 5


def strip(pin):
    """Holes that are the same piece of metal."""
    board, name = pin.split(":")
    if board in sim.BOARDS:
        m = re.fullmatch(r"(\d+[tb])\.[a-j]", name)
        return f"{board}:{m[1] if m else name.split('.')[0]}"
    return pin


class Bench:
    """A day's circuit, with chosen pins HIGH or LOW, buttons held and wires pulled out."""

    def __init__(self, day, high=(), low=(), held=(), key=False, pulled=None):
        with open(sim.path(day)) as f:
            d = json.load(f)
        self.parts = {p["id"]: p for p in d["parts"]}
        self.parent = {}
        self.high, self.low = [f"mega:{p}" for p in high], [f"mega:{p}" for p in low]
        for a, b, *_ in d["connections"]:
            if pulled not in ((a, b), (b, a)):
                self.join(a, b)
        for name, p in self.parts.items():
            kind = p["type"][6:]
            if kind == "resistor" and p["attrs"]["value"] != "10000":      # the pull-down only holds, it doesn't feed
                self.join(f"{name}:1", f"{name}:2")
            if kind == "pushbutton-6mm" and name in held:
                self.join(f"{name}:1.r", f"{name}:2.l")
        if "key" in self.parts:
            self.join("key:2", "key:3" if key else "key:1")
        self.relays = {k for k in sim.RELAYS if f"relay{k}" in self.parts and self.clicks(k)}
        for k in sim.RELAYS:
            if f"relay{k}" in self.parts:
                self.join(f"relay{k}:COM", f"relay{k}:NO" if k in self.relays else f"relay{k}:NC")

    def find(self, pin):
        n = strip(pin)
        while self.parent.get(n, n) != n:
            n = self.parent[n]
        return n

    def join(self, a, b):
        self.parent[self.find(a)] = self.find(b)

    def same(self, a, b):
        return self.find(a) == self.find(b)

    def flows(self, a, b):
        """Is a on a supply's live side, and b on the same supply's way back?"""
        battery = self.same(a, "aa3:+") and self.same(b, f"aa1:{sim.MINUS}")
        mega = any(self.same(a, p) for p in ["mega:5V", *self.high]) and any(self.same(b, p) for p in ["mega:GND.4", *self.low])
        return battery or mega

    def clicks(self, k):
        """IN pulled LOW turns the transistor on, if there's a battery on it and the earths are joined."""
        return (any(self.same(f"q{k}:B", p) for p in self.low) and self.same(f"q{k}:E", "aa3:+")
                and self.same("mega:GND.4", f"aa1:{sim.MINUS}") and self.same(f"q{k}:C", f"relay{k}:COIL+")
                and self.same(f"relay{k}:COIL-", f"aa1:{sim.MINUS}"))

    def lit(self):
        return {n for n, p in self.parts.items() if p["type"] == "wokwi-led" and self.flows(f"{n}:A", f"{n}:C")}

    def pressed(self, pin):
        return self.same(f"mega:{pin}", "mega:GND.4")


def wire(day, a, b):
    """The wire between two parts, by the parts' names or whole pins."""
    with open(sim.path(day)) as f:
        found = [(x, y) for x, y, *_ in json.load(f)["connections"]
                 if (x == a or x.startswith(a + ":")) and (y == b or y.startswith(b + ":"))]
    assert len(found) == 1, f"{len(found)} wires from {a} to {b} on day {day}"
    return found[0]


def off(*on):
    """All the relay pins are HIGH, which is off, apart from these."""
    return {"high": [p for k, p in RELAY_PINS.items() if k not in on], "low": [RELAY_PINS[k] for k in on]}


class Files(unittest.TestCase):
    def test_up_to_date(self):
        for day in sim.SKETCHES:
            with open(sim.path(day)) as f:
                self.assertEqual(f.read(), sim.bench(day).json(), f"day {day}: run make sim")

    def test_every_wire_ends_on_a_part(self):
        for day in sim.SKETCHES:
            s = sim.bench(day)
            names = [p["id"] for p in s.parts]
            self.assertEqual(len(names), len(set(names)))
            for a, b, *_ in s.wires:
                for pin in (a, b):
                    self.assertIn(pin.split(":")[0], names)

    def test_no_part_that_earths_itself(self):
        # Velxio joins any part's GND or VSS pin to earth with no wire, which would hide an earth fault.
        for day in sim.SKETCHES:
            for p in sim.bench(day).parts:
                self.assertNotIn(p["type"], ("wokwi-power-supply", "wokwi-potentiometer", "wokwi-lcd1602"))

    def test_mega_pins_are_in_the_pin_map(self):
        with open(PIN_MAP) as f:
            text = f.read()
        known = set(re.findall(r"\bD(\d+)\b", text)) | {str(n) for a, b in re.findall(r"D(\d+)–D(\d+)", text) for n in range(int(a), int(b) + 1)}
        for a, b, *_ in sim.bench(LAST).wires:
            for pin in (a, b):
                board, name = pin.split(":")
                if board == "mega" and name not in ("5V", "GND.4"):
                    self.assertIn(name, known)

    def test_sketches_have_every_file_they_include(self):
        for day, sketches in sim.SKETCHES.items():
            for name, folder in sketches:
                files = sim.sketch(day, folder)
                self.assertEqual(sum(f.endswith(".ino") for f in files), 1, f"day {day} {name}")
                for text in files.values():
                    for needed in re.findall(r'#include "(.+?)"', text):
                        self.assertIn(needed, files)


class Day2(unittest.TestCase):
    def test_lamps_and_button(self):
        self.assertEqual(Bench(2).lit(), {"battery-lamp"})
        self.assertFalse(Bench(2).pressed(32))
        held = Bench(2, high=["6"], held=["AUX2"])
        self.assertTrue(held.pressed(32))
        self.assertEqual(held.lit(), {"battery-lamp", "aux2-lamp"})

    def test_shared_earth_pulled(self):
        b = Bench(2, high=["6"], held=["AUX2"], pulled=wire(2, "mega:GND.4", "main"))
        self.assertEqual(b.lit(), {"battery-lamp"})
        self.assertFalse(b.pressed(32))


class Day3(unittest.TestCase):
    def test_key(self):
        self.assertFalse(Bench(3).same("mega:22", "mega:5V"))
        self.assertTrue(Bench(3, key=True).same("mega:22", "mega:5V"))

    def test_relay(self):
        self.assertEqual(Bench(3, high=["40"]).lit(), {"battery-lamp"})
        self.assertEqual(Bench(3, low=["40"]).lit(), {"battery-lamp", "in1-light", "ignition-lamp"})

    def test_the_two_5v_supplies_never_meet(self):
        for day in range(2, LAST + 1):
            self.assertFalse(Bench(day, key=True, held=["AUX2"]).same("mega:5V", "aa3:+"))

    def test_faults(self):
        b = Bench(3, low=["40"], pulled=wire(3, "main", "relays:tp.1"))
        self.assertEqual((b.lit(), b.relays), ({"battery-lamp", "in1-light"}, set()))
        b = Bench(3, low=["40"], pulled=wire(3, "main", "relay1:COM"))
        self.assertEqual((b.lit(), b.relays), ({"battery-lamp", "in1-light"}, {1}))


class Day4(unittest.TestCase):
    BUTTONS = {"LEFT": 23, "RIGHT": 24, "LIGHT": 25, "START": 26, "HORN": 27, "AUX2": 32}

    def test_each_button_works_its_own_pin(self):
        for name in self.BUTTONS:
            b = Bench(4, held=[name])
            self.assertEqual([n for n, pin in self.BUTTONS.items() if b.pressed(pin)], [name])

    def test_handlebar_earth_pulled(self):
        b = Bench(4, held=self.BUTTONS, pulled=wire(4, "main", "bar"))
        self.assertEqual([n for n, pin in self.BUTTONS.items() if b.pressed(pin)], ["AUX2"])


class Day5(unittest.TestCase):
    def lamps(self, **kw):
        return {n for n in Bench(5, **kw).lit() if n.startswith(("front", "rear"))}

    def test_sides(self):
        self.assertEqual(self.lamps(**off(1)), set())
        self.assertEqual(self.lamps(**off(1, 5)), {"front-left", "rear-left"})
        self.assertEqual(self.lamps(**off(1, 6)), {"front-right", "rear-right"})

    def test_hazards_with_the_key_off(self):
        self.assertEqual(self.lamps(**off(5, 6)), {"front-left", "rear-left", "front-right", "rear-right"})
        self.assertNotIn("ignition-lamp", Bench(5, **off(5, 6)).lit())

    def test_tell_tale(self):
        self.assertIn("tell-tale", Bench(5, high=["7"]).lit())

    def test_faults(self):
        self.assertEqual(self.lamps(**off(5, 6), pulled=wire(5, "main", "lamp")), set())
        self.assertEqual(self.lamps(**off(5), pulled=("lamp:29t.b", "lamp:29b.f")), {"front-left"})


if __name__ == "__main__":
    unittest.main()
