"""tools/restyle.py: the theme and the wire labels (no WireViz needed)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import restyle  # noqa: E402
import wiring  # noqa: E402

THEME = {"options": {"fontname": "Inter"}, "new_title": "#NEW", "title": "#OLD",
         "parts": {"Mega": {"bgcolor": "#E3F3F4", "image": {"src": "docs/assets/icons/mega.png"}}}}

DAY1 = {"connectors": {"Mac": {"pinlabels": ["VBUS", "GND"]},
                       "Mega": {"pins": ["USB1", "USB4"], "pinlabels": ["VBUS", "GND"]}},
        "cables": {"USB": {"wirecount": 2, "colors": ["RD", "BK"]}},
        "connections": [[{"Mac": ["1-2"]}, {"USB": ["1-2"]}, {"Mega": ["USB1", "USB4"]}]]}
DAY2 = {"connectors": {"LED": {"pinlabels": ["A", "K"]}, "Mega": {"pins": [7], "pinlabels": ["D7"]}},
        "cables": {"J1": {"colors": ["GN"]}},
        "connections": [[{"Mega": [7]}, {"J1": [1]}, {"LED": [1]}]]}


class ApplyTheme(unittest.TestCase):
    def test_new_parts_get_the_new_title_bar_instead_of_the_yellow_fill(self):
        doc = restyle.apply_theme(wiring.merge_days([DAY1, DAY2]), THEME)
        self.assertEqual(doc["connectors"]["LED"]["bgcolor_title"], "#NEW")
        self.assertNotIn("bgcolor", doc["connectors"]["LED"])
        self.assertEqual(doc["connectors"]["Mac"]["bgcolor_title"], "#OLD")

    def test_part_style_options_and_absolute_image_path(self):
        doc = restyle.apply_theme(wiring.merge_days([DAY1]), THEME)
        mega = doc["connectors"]["Mega"]
        self.assertEqual(mega["bgcolor"], "#E3F3F4")
        self.assertTrue(os.path.isabs(mega["image"]["src"]))
        self.assertEqual(doc["options"]["fontname"], "Inter")

    def test_inputs_are_not_changed(self):
        merged = wiring.merge_days([DAY1])
        restyle.apply_theme(merged, THEME)
        self.assertNotIn("bgcolor_title", merged["connectors"]["Mega"])


class WireInfo(unittest.TestCase):
    def test_labels_name_colour_and_both_ends_by_pin_label(self):
        info = restyle.wire_info(wiring.merge_days([DAY1, DAY2]))
        self.assertEqual(info[("USB", 2)], "USB wire 2 (black): Mac GND → Mega GND")
        self.assertEqual(info[("J1", 1)], "J1 wire 1 (green): Mega D7 → LED A")


if __name__ == "__main__":
    unittest.main()
