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
    if place.startswith(("bar:", "lamp:")):            # the small boards: none of their rails are joined
        board, hole = place.split(":")
        row, col = bb.split(hole, 30)
        return f"{board}:{row}" if len(row) > 1 else f"{board}:{col}{'top' if row in 'abcde' else 'bottom'}"
    row, col = bb.split(place)
    if len(row) > 1:
        return "EARTH" if row[-1] == "-" else {"top+": "BATT", "bot+": "IGN"}[row]
    return f"{col}{'top' if row in 'abcde' else 'bottom'}"


def nets(step, pressed=False, day=2, relay=False, key=False, jumper=False, turns=()):
    """Join nets through wires (and a pressed button). LEDs and resistors stay separate."""
    parent = {}

    def find(n):
        while parent.get(n, n) != n:
            n = parent[n]
        return n

    s = bb.DAYS[day][step]
    # Inside the parts: relay 1 joins COM to NO when it's on and NC when it's off.
    inside = [("relay:COM1", "relay:NO1" if relay else "relay:NC1")]
    inside += [(f"relay:COM{k}", f"relay:NO{k}" if k in turns else f"relay:NC{k}") for k in (5, 6)]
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
        self.assertEqual(re.search(r"RELAY_PINS\[RELAY_COUNT\] = \{(\d+),", pins)[1], bb.D40_WIRE["joins"][0][5:])


class Day4Circuits(unittest.TestCase):
    """Five buttons on the handlebar board, on top of Day 3's wiring."""

    def n(self, step=26, **how):
        return nets(step, day=4, **how)

    def test_each_button_joins_its_own_pin_to_the_mega_ground(self):
        up, down = self.n(), self.n(pressed=True)
        pins = [f"mega:{pin}" for _, pin, _, _ in bb.BARS]
        self.assertEqual(len({up(p) for p in pins}), 5, "no two buttons share a wire")
        for pin in pins:
            self.assertNotEqual(up(pin), up("mega:GND"), pin)
            self.assertEqual(down(pin), down("mega:GND"), pin)

    def test_step_27_kills_all_five_but_not_aux2(self):
        n = self.n(27, pressed=True)
        for _, pin, _, _ in bb.BARS:
            self.assertNotEqual(n(f"mega:{pin}"), n("EARTH"), pin)
        self.assertEqual(n("mega:32"), n("mega:GND"))

    def test_step_28_earths_left_and_only_left(self):
        n = self.n(28)
        self.assertEqual([pin for _, pin, _, _ in bb.BARS if n(f"mega:{pin}") == n("EARTH")], [23])

    def test_every_mega_wire_has_a_terminal_on_the_breakout(self):
        wired = {j[5:] for p in bb.ALL_DAY3 for j in p["joins"] if j.startswith("mega:")}
        self.assertEqual({part["joins"][0][5:] for part, _ in bb.MOVED}, wired)
        names = [name for block in bb.BREAKOUT for name in block]
        self.assertEqual({len(block) for block in bb.BREAKOUT}, {12})
        for pin in range(54):
            self.assertEqual(names.count(str(pin)), 1, pin)
        for pin in wired | {str(pin) for _, pin, _, _ in bb.BARS}:
            block, place = bb.terminal(pin)
            self.assertEqual(bb.BREAKOUT[block][place], pin)

    def test_bench_pictures_show_the_breakout(self):
        for step in bb.DAY4:
            s = bb.DAY4[step]
            if s.get("breakout"):
                continue
            svg = bb.draw(step, day=4)
            self.assertNotIn("Wokwi", svg, step)
            for part in s["parts"]:
                if part["joins"][0].startswith("mega:"):
                    x, y = bb.terminal_at(part["joins"][0][5:])
                    self.assertIn(f'd="M{x:.1f},{y:.1f} L', svg, (step, part["joins"]))

    def test_breakout_wires_keep_out_of_each_others_way(self):
        lanes = {}
        for part in bb.ALL_DAY3 + bb.BAR_SIGNALS:
            if part["joins"][0].startswith("mega:"):
                (_, y), (x, _), (_, turn) = bb.on_breakout(part)[:3]
                for x2, lo, hi in lanes.values():
                    if min(y, turn) < hi and lo < max(y, turn):
                        self.assertGreater(abs(x - x2), 4, part["joins"])
                lanes[part["joins"]] = (x, min(y, turn), max(y, turn))

    def test_no_button_wire_is_red_or_black(self):
        for part in bb.BAR_SIGNALS + bb.BAR_EARTHS:
            self.assertNotIn(part["colour"], (bb.RED, bb.BLACK), part["joins"])

    def test_a_jumper_can_stand_in_for_each_button(self):
        with open(os.path.join(DAY02, "..", "day04", "teach.sh"), encoding="utf-8") as f:
            lesson = f.read()
        n = self.n()
        for name, pin, _, _ in bb.BARS:
            top, bottom = re.search(rf"- {name}: (b\d+) to (i\d+)\n", lesson).groups()
            self.assertEqual(n(f"bar:{top}"), n(f"mega:{pin}"), name)
            self.assertEqual(n(f"bar:{bottom}"), n("EARTH"), name)

    def test_nothing_new_touches_a_supply(self):
        for step in bb.DAY4:
            n = self.n(step, pressed=True, relay=True, key=True)
            self.assertEqual(len({n("BATT"), n("mega:5V"), n("EARTH")}), 3, step)
            for _, pin, _, _ in bb.BARS:
                self.assertNotIn(n(f"mega:{pin}"), (n("BATT"), n("mega:5V")), (step, pin))

    def test_no_two_ends_share_a_hole(self):
        for step, s in bb.DAY4.items():
            ends = [j for p in s["parts"] for j in p["joins"]]
            self.assertEqual(len(ends), len(set(ends)), step)

    def test_pins_match_the_firmware(self):
        with open(os.path.join(DAY02, "..", "firmware", "loom", "src", "pins.h"), encoding="utf-8") as f:
            pins = f.read()
        inputs = re.search(r"INPUT_PINS\[INPUT_COUNT\] = \{(.*)\}", pins)[1].split(", ")
        self.assertEqual(inputs, [*(str(pin) for _, pin, _, _ in bb.BARS), bb.D32_WIRE["joins"][0][5:]])
        self.assertEqual(re.search(r"PIN_AUX2_OUT = (\d+)", pins)[1], bb.D6_WIRE["joins"][0][5:])


class Day5Circuits(unittest.TestCase):
    """The tell-tale, relays 5 and 6, and the lamp board, on top of Day 4's wiring."""

    LAMPS = [*zip(bb.FRONT_LEDS, bb.FRONT_RES), *zip(bb.REAR_LEDS, bb.REAR_RES)]      # FL, FR, RL, RR

    def n(self, step=25, **how):
        return nets(step, day=5, **how)

    def working(self, n):
        """Which lamps have both a live feed from BATT and a way home?"""
        out = []
        for name, (led, res) in zip(("FL", "FR", "RL", "RR"), self.LAMPS):
            long, short = led["joins"]
            self.assertEqual(n(short), n(res["joins"][0]), name)
            self.assertNotEqual(n(long), n(short), name)
            if n(long) == n("BATT") and n(res["joins"][1]) == n("EARTH"):
                out.append(name)
        return out

    def test_each_relay_lights_its_own_side(self):
        self.assertEqual(self.working(self.n()), [])
        self.assertEqual(self.working(self.n(turns=(5,))), ["FL", "RL"])
        self.assertEqual(self.working(self.n(turns=(6,))), ["FR", "RR"])

    def test_hazards_work_with_the_key_and_relay_1_off(self):
        n = self.n(27, turns=(5, 6), relay=False, key=False)
        self.assertEqual(self.working(n), ["FL", "FR", "RL", "RR"])
        self.assertNotEqual(n("IGN"), n("BATT"))

    def test_step_28_kills_every_lamp_but_not_the_relays(self):
        n = self.n(28, turns=(5, 6))
        self.assertEqual(self.working(n), [])
        self.assertEqual(n("relay:JD-VCC"), n("BATT"))
        self.assertEqual(n("relay:GND"), n("EARTH"))

    def test_step_29_kills_only_the_rear_left(self):
        self.assertEqual(self.working(self.n(29, turns=(5, 6))), ["FL", "FR", "RR"])

    def test_tell_tale_runs_from_d7_to_the_mega_ground(self):
        for step in bb.DAY5:
            n = self.n(step)
            long, short = bb.TELL_LED["joins"]
            self.assertEqual(n(long), n("mega:7"), step)
            self.assertEqual(n(short), n(bb.TELL_RES["joins"][0]), step)
            self.assertEqual(n(bb.TELL_RES["joins"][1]), n("mega:GND"), step)
            self.assertNotEqual(n(long), n(short), step)

    def test_signals_reach_the_right_relays(self):
        n = self.n()
        self.assertEqual(n("relay:IN5"), n("mega:44"))
        self.assertEqual(n("relay:IN6"), n("mega:45"))
        self.assertEqual(n("relay:IN1"), n("mega:40"))

    def test_earlier_days_still_work(self):
        n = self.n(pressed=True, relay=True, key=True)
        for _, pin, _, _ in bb.BARS:
            self.assertEqual(n(f"mega:{pin}"), n("mega:GND"), pin)
        self.assertEqual(n("IGN"), n("BATT"))
        self.assertEqual(n("mega:22"), n("mega:5V"))

    def test_nothing_shorts_a_supply_or_feeds_a_pin(self):
        for step in bb.DAY5:
            n = self.n(step, pressed=True, relay=True, key=True, turns=(5, 6))
            self.assertEqual(len({n("BATT"), n("mega:5V"), n("EARTH")}), 3, step)
            for pin in (7, 44, 45):
                self.assertNotIn(n(f"mega:{pin}"), (n("BATT"), n("mega:5V"), n("EARTH")), (step, pin))

    def test_every_led_has_its_own_220_ohm_resistor(self):
        starts = [res["joins"][0] for _, res in self.LAMPS]
        self.assertEqual(len({net(s) for s in starts}), 4)
        for _, res in self.LAMPS:
            self.assertNotIn("bands", res)             # 220 is what the picture draws unless told

    def test_red_is_power_and_black_is_earth(self):
        n = self.n()
        for part in bb.ALL_DAY5[len(bb.ALL_DAY4):]:
            if part["kind"] != "wire":
                continue
            self.assertEqual(part["colour"] == bb.RED, n(part["joins"][0]) == n("BATT"), part["joins"])
            self.assertEqual(part["colour"] == bb.BLACK, n(part["joins"][0]) == n("EARTH"), part["joins"])

    def test_breakout_wires_keep_out_of_each_others_way(self):
        lanes = []
        for part in bb.ALL_DAY5:
            if part["joins"][0].startswith("mega:"):
                (_, y), (x, _), (_, turn) = bb.on_breakout(part)[:3]
                for x2, lo, hi in lanes:
                    if min(y, turn) < hi and lo < max(y, turn):
                        self.assertGreater(abs(x - x2), 4, part["joins"])
                lanes.append((x, min(y, turn), max(y, turn)))

    def test_no_two_ends_share_a_hole(self):
        for step, s in bb.DAY5.items():
            ends = [j for p in s["parts"] for j in p["joins"]]
            self.assertEqual(len(ends), len(set(ends)), step)

    def test_pins_match_the_firmware(self):
        with open(os.path.join(DAY02, "..", "firmware", "loom", "src", "pins.h"), encoding="utf-8") as f:
            pins = f.read()
        relays = re.search(r"RELAY_PINS\[RELAY_COUNT\] = \{(.*)\}", pins)[1].split(", ")
        self.assertEqual([relays[4], relays[5]], [w["joins"][0][5:] for w in bb.TURN_SIGNALS])
        self.assertEqual(re.search(r"PIN_TELL_TURN = (\d+)", pins)[1], bb.TELL_WIRE["joins"][0][5:])


if __name__ == "__main__":
    unittest.main()
