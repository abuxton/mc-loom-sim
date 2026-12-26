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
    if place.startswith("mega:"):
        return place
    row, col = bb.split(place)
    if len(row) > 1:
        return "EARTH" if row[-1] == "-" else {"top+": "BATT", "bot+": "IGN"}[row]
    return f"{col}{'top' if row in 'abcde' else 'bottom'}"


def nets(step, pressed=False):
    """Join nets through wires (and a pressed button). LEDs and resistors stay separate."""
    parent = {}

    def find(n):
        while parent.get(n, n) != n:
            n = parent[n]
        return n

    s = bb.STEPS[step]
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
        for step in bb.STEPS:
            svg = bb.draw(step)
            xml.dom.minidom.parseString(svg)
            with open(os.path.join(bb.OUT, f"day02-step{step:02d}.svg")) as f:
                self.assertEqual(f.read(), svg, f"step {step}: run make wiring")

    def test_a_hole_that_does_not_exist_is_an_error(self):
        for hole in ("a64", "top+19", "bot-1"):
            with self.assertRaises(ValueError):
                bb.split(hole)


if __name__ == "__main__":
    unittest.main()
