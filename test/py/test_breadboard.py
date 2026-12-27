"""Follow the wires in the breadboard pictures: do the drawn circuits actually work?"""
import os
import re
import sys
import unittest
import xml.dom.minidom

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import breadboard as bb  # noqa: E402

DAY02 = os.path.join(os.path.dirname(__file__), "..", "..", "day02")


def net(place):
    """Which strip of metal a hole belongs to."""
    if place.startswith(("mega:", "relay:", "key:")):
        return "relay:GND" if place == "relay:GND2" else "relay:VCC" if place == "relay:VCC2" else place
    row, col = bb.split(place)
    if len(row) > 1:
        return "EARTH" if row[-1] == "-" else {"top+": "BATT", "bot+": "IGN"}[row]
    return f"{col}{'top' if row in 'abcde' else 'bottom'}"


def nets(step, pressed=False, day=2, relay=False, key=False, jumper=False):
    """Join nets through wires (and a pressed button). LEDs and resistors stay separate."""
    parent = {}

    def find(n):
        while parent.get(n, n) != n:
            n = parent[n]
        return n

    s = bb.DAYS[day][step]
    # Inside the parts: relay 1 joins COM to NO when it's on and NC when it's off.
    inside = [("relay:COM1", "relay:NO1" if relay else "relay:NC1")]
    inside += [("key:1", "key:2")] if key else []
    inside += [("relay:VCC", "relay:JD-VCC")] if jumper else []
    for a, b in inside if day > 2 else []:
        parent[find(a)] = find(b)
    for p in s["parts"]:
        if p is s.get("pulled"):
            continue
        if p["kind"] == "wire" or (p["kind"] == "button" and pressed):
            a, b = (find(net(j)) for j in p["joins"])
            parent[a] = b
    return lambda place: find(place if place in ("BATT", "IGN", "EARTH") else net(place))


class Circuits(unittest.TestCase):
    def lamp(self, n, led, resistor, feed, earth="EARTH"):
        long, short = led["joins"]
        self.assertEqual(n(long), n(feed), "long leg to the feed")
        self.assertEqual(n(short), n(resistor["joins"][0]), "short leg to the resistor")
        self.assertEqual(n(resistor["joins"][1]), n(earth), "resistor to earth")
        self.assertNotEqual(n(long), n(short), "LED isn't shorted out")

    def test_battery_lamp_runs_from_batt_to_earth(self):
        for step in (10, 11, 15, 22):
            self.lamp(nets(step), bb.BATT_LED, bb.BATT_RES, "BATT")

    def test_step_12_moves_the_lamp_to_the_dead_rail(self):
        self.lamp(nets(12), bb.BATT_LED, bb.BATT_RES, "IGN")

    def test_aux2_lamp_runs_from_d6_to_the_mega_ground(self):
        self.lamp(nets(15), bb.AUX_LED, bb.AUX_RES, "mega:6", "mega:GND")

    def test_button_joins_d32_to_earth_only_when_pressed(self):
        self.assertNotEqual(nets(15)("mega:32"), nets(15)("mega:GND"))
        n = nets(15, pressed=True)
        self.assertEqual(n("mega:32"), n("mega:GND"))

    def test_nothing_shorts_the_supply(self):
        for step in bb.STEPS:
            n = nets(step, pressed=True)
            self.assertEqual(len({n("BATT"), n("IGN"), n("EARTH")}), 3, step)
            self.assertNotIn(n("BATT"), (n("mega:GND"), n("mega:6"), n("mega:32")))

    def test_step_22_cuts_the_mega_off_from_earth(self):
        self.assertNotEqual(nets(22)("mega:GND"), nets(22)("EARTH"))

    def test_no_two_ends_share_a_hole(self):
        for step, s in bb.STEPS.items():
            ends = [j for p in s["parts"] for j in p["joins"]]
            self.assertEqual(len(ends), len(set(ends)), step)

    def test_pins_match_the_sketch(self):
        with open(os.path.join(DAY02, "bench", "button_led", "button_led.ino"), encoding="utf-8") as f:
            sketch = f.read()
        self.assertEqual(re.search(r"AUX2_BUTTON = (\d+)", sketch)[1], bb.D32_WIRE["joins"][0][5:])
        self.assertEqual(re.search(r"AUX2_LAMP = (\d+)", sketch)[1], bb.D6_WIRE["joins"][0][5:])

    def test_pictures_are_valid_and_up_to_date(self):
        for day, steps in bb.DAYS.items():
            for step in steps:
                svg = bb.draw(step, day)
                xml.dom.minidom.parseString(svg)
                with open(os.path.join(bb.OUT, f"day{day:02d}-step{step:02d}.svg")) as f:
                    self.assertEqual(f.read(), svg, f"day {day} step {step}: run make wiring")

    def test_a_hole_that_does_not_exist_is_an_error(self):
        for hole in ("a64", "top+19", "bot-1"):
            with self.assertRaises(ValueError):
                bb.split(hole)


class Day3Circuits(unittest.TestCase):
    """The relay board and the key, on top of Day 2's wiring."""

    lamp = Circuits.lamp

    def n(self, step=21, **how):
        return nets(step, day=3, **how)

    def test_day_2_circuits_still_work(self):
        for step in bb.DAY3:
            n = self.n(step, pressed=True)
            self.lamp(n, bb.BATT_LED, bb.BATT_RES, "BATT")
            self.lamp(n, bb.AUX_LED, bb.AUX_RES, "mega:6", "mega:GND")
            self.assertEqual(n("mega:32"), n("mega:GND"))

    def test_the_two_5v_supplies_never_meet(self):
        for step in bb.DAY3:
            for relay in (False, True):
                n = self.n(step, relay=relay, key=True, pressed=True)
                self.assertNotEqual(n("BATT"), n("mega:5V"), step)
                for feed in ("BATT", "mega:5V", "IGN"):
                    self.assertNotEqual(n(feed), n("EARTH"), (step, feed))
        n = self.n(jumper=True)
        self.assertEqual(n("BATT"), n("mega:5V"), "which is why the jumper comes off")

    def test_coils_run_from_batt_and_signals_from_the_mega(self):
        n = self.n()
        self.assertEqual(n("relay:JD-VCC"), n("BATT"))
        self.assertEqual(n("relay:GND"), n("EARTH"))
        self.assertEqual(n("relay:VCC"), n("mega:5V"))
        self.assertEqual(n("relay:IN1"), n("mega:40"))

    def test_ign_rail_is_live_only_with_relay_1_on(self):
        self.assertNotEqual(self.n()("IGN"), self.n()("BATT"))
        n = self.n(relay=True)
        self.assertEqual(n("IGN"), n("BATT"))
        self.lamp(n, bb.IGN_LED, bb.IGN_RES, "IGN")

    def test_key_takes_the_megas_5v_to_d22(self):
        off, on = self.n(), self.n(key=True)
        self.assertNotEqual(off("mega:22"), off("mega:5V"))
        self.assertEqual(on("mega:22"), on("mega:5V"))
        a, b = bb.PULL_DOWN["joins"]
        self.assertEqual(off(a), off("mega:22"))
        self.assertEqual(off(b), off("EARTH"))

    def test_step_28_kills_the_rail_with_the_relay_still_on(self):
        n = self.n(28, relay=True, key=True)
        self.assertNotEqual(n("IGN"), n("BATT"))
        self.assertEqual(n("relay:JD-VCC"), n("BATT"))

    def test_no_two_ends_share_a_hole(self):
        for step, s in bb.DAY3.items():
            ends = [j for p in s["parts"] for j in p["joins"]]
            self.assertEqual(len(ends), len(set(ends)), step)

    def test_pins_match_the_firmware(self):
        with open(os.path.join(DAY02, "..", "firmware", "loom", "src", "pins.h"), encoding="utf-8") as f:
            pins = f.read()
        self.assertEqual(re.search(r"PIN_LOCK = (\d+)", pins)[1], bb.LOCK_WIRE["joins"][0][5:])
        self.assertEqual(re.search(r"= \{(\d+),", pins)[1], bb.D40_WIRE["joins"][0][5:])


if __name__ == "__main__":
    unittest.main()
