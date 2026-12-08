"""Tests for tools/wiring.py: merging per-day WireViz files into one cumulative diagram."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from wiring import HIGHLIGHT, merge_days  # noqa: E402

DAY1 = {
    "connectors": {
        "Mac": {"type": "MacBook", "pinlabels": ["VBUS", "D+", "D-", "GND"]},
        "Mega": {"type": "Arduino Mega 2560", "pins": ["USB1", "USB2", "USB3", "USB4"],
                 "pinlabels": ["VBUS", "D+", "D-", "GND"]},
    },
    "cables": {"USB": {"wirecount": 4, "colors": ["RD", "GN", "WH", "BK"]}},
    "connections": [[{"Mac": [1, 2, 3, 4]}, {"USB": [1, 2, 3, 4]}, {"Mega": ["USB1", "USB2", "USB3", "USB4"]}]],
}
DAY2 = {
    "connectors": {
        "MB102": {"type": "MB102 power module", "pinlabels": ["5V", "GND"]},
        "Mega": {"pins": ["GND1", 22], "pinlabels": ["GND", "D22"]},   # extends the Day 1 Mega
    },
    "cables": {"W_BATT": {"wirecount": 2, "colors": ["RD", "BK"]}},
    "connections": [[{"MB102": [1, 2]}, {"W_BATT": [1, 2]}, {"Mega": ["GND1", 22]}]],
}


class MergeDays(unittest.TestCase):
    def test_day_one_alone_highlights_everything(self):
        doc = merge_days([DAY1])
        for name, part in list(doc["connectors"].items()) + list(doc["cables"].items()):
            self.assertEqual(part.get("bgcolor"), HIGHLIGHT, name)

    def test_only_the_newest_day_is_highlighted(self):
        doc = merge_days([DAY1, DAY2])
        self.assertNotIn("bgcolor", doc["connectors"]["Mac"])
        self.assertNotIn("bgcolor", doc["cables"]["USB"])
        self.assertEqual(doc["connectors"]["MB102"]["bgcolor"], HIGHLIGHT)
        self.assertEqual(doc["cables"]["W_BATT"]["bgcolor"], HIGHLIGHT)

    def test_connections_from_every_day_in_order(self):
        doc = merge_days([DAY1, DAY2])
        self.assertEqual(doc["connections"], DAY1["connections"] + DAY2["connections"])

    def test_a_later_day_adds_pins_to_an_existing_connector(self):
        mega = merge_days([DAY1, DAY2])["connectors"]["Mega"]
        self.assertEqual(mega["pins"], ["USB1", "USB2", "USB3", "USB4", "GND1", 22])
        self.assertEqual(mega["pinlabels"], ["VBUS", "D+", "D-", "GND", "GND", "D22"])
        self.assertEqual(mega["type"], "Arduino Mega 2560")
        self.assertNotIn("bgcolor", mega)

    def test_redefining_a_cable_names_both_days(self):
        day2 = copy.deepcopy(DAY2)
        day2["cables"]["USB"] = {"wirecount": 2}
        with self.assertRaisesRegex(ValueError, r"cable USB is defined on day 1 and day 2"):
            merge_days([DAY1, day2])

    def test_inputs_are_not_changed(self):
        before = copy.deepcopy([DAY1, DAY2])
        merge_days([DAY1, DAY2])
        self.assertEqual([DAY1, DAY2], before)

    def test_options_and_metadata_come_from_the_first_day_that_sets_them(self):
        d1 = dict(DAY1, metadata={"title": "Day 1"})
        d2 = dict(DAY2, metadata={"title": "Day 2"}, options={"fontname": "arial"})
        doc = merge_days([d1, d2])
        self.assertEqual(doc["metadata"], {"title": "Day 1"})
        self.assertEqual(doc["options"], {"fontname": "arial"})


    def test_a_pinlabels_only_connector_gets_pins_numbered_from_one(self):
        mac = merge_days([DAY1])["connectors"]["Mac"]
        self.assertEqual(mac["pins"], [1, 2, 3, 4])

    def test_repeating_a_pin_with_the_same_label_is_fine(self):
        day3 = {"connectors": {"Mega": {"pins": [22], "pinlabels": ["D22"]}}}
        mega = merge_days([DAY1, DAY2, day3])["connectors"]["Mega"]
        self.assertEqual(mega["pins"].count(22), 1)

    def test_relabelling_a_pin_is_an_error(self):
        day3 = {"connectors": {"Mega": {"pins": [22], "pinlabels": ["D23"]}}}
        with self.assertRaisesRegex(ValueError, r"connector Mega pin 22 is 'D22' on day 2 and 'D23' on day 3"):
            merge_days([DAY1, DAY2, day3])

    def test_adding_pins_without_pin_numbers_is_an_error(self):
        day2 = {"connectors": {"Mega": {"pinlabels": ["D22"]}}}
        with self.assertRaisesRegex(ValueError, r"day 2: connector Mega .* needs pins"):
            merge_days([DAY1, day2])

    def test_changing_a_connector_setting_is_an_error(self):
        day2 = {"connectors": {"Mega": {"type": "Arduino Uno"}}}
        with self.assertRaisesRegex(ValueError, r"connector Mega: type is 'Arduino Mega 2560' on day 1 and 'Arduino Uno' on day 2"):
            merge_days([DAY1, day2])

    def test_an_unsupported_top_level_key_is_an_error(self):
        day2 = dict(DAY2, tweak={"append": "x"})
        with self.assertRaisesRegex(ValueError, r"day 2: top-level key 'tweak' isn't supported"):
            merge_days([DAY1, day2])

    def test_errors_use_the_real_day_numbers(self):
        day3 = copy.deepcopy(DAY2)
        day3["cables"]["USB"] = {"wirecount": 2}
        with self.assertRaisesRegex(ValueError, r"cable USB is defined on day 1 and day 3"):
            merge_days([DAY1, day3], numbers=[1, 3])


if __name__ == "__main__":
    unittest.main()
