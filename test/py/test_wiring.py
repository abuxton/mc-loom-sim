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
        "Mega": {"type": "Arduino Mega 2560", "pinlabels": ["VBUS", "D+", "D-", "GND"]},
    },
    "cables": {"USB": {"wirecount": 4, "colors": ["RD", "GN", "WH", "BK"]}},
    "connections": [[{"Mac": [1, 2, 3, 4]}, {"USB": [1, 2, 3, 4]}, {"Mega": [1, 2, 3, 4]}]],
}
DAY2 = {
    "connectors": {
        "MB102": {"type": "MB102 power module", "pinlabels": ["5V", "GND"]},
        "Mega": {"pinlabels": ["GND", "D22"]},          # extends the Day 1 Mega
    },
    "cables": {"W_BATT": {"wirecount": 2, "colors": ["RD", "BK"]}},
    "connections": [[{"MB102": [1, 2]}, {"W_BATT": [1, 2]}, {"Mega": [4, 5]}]],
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
        self.assertEqual(mega["pinlabels"], ["VBUS", "D+", "D-", "GND", "D22"])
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


if __name__ == "__main__":
    unittest.main()
