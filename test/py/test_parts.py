"""The parts list: every picture is current, on the page, and described."""
import os
import re
import sys
import unittest
import xml.dom.minidom

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import parts  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


class PartsList(unittest.TestCase):
    page = read("docs", "parts.md")

    def test_pictures_are_valid_and_up_to_date(self):
        for name in parts.PARTS:
            svg = parts.draw(name)
            xml.dom.minidom.parseString(svg)
            self.assertEqual(read("docs", "parts", f"{name}.svg"), svg, f"{name}: run make wiring")

    def test_the_page_uses_every_picture_and_no_others(self):
        self.assertEqual(set(re.findall(r'src="parts/([\w-]+)\.svg"', self.page)), set(parts.PARTS))

    def test_every_picture_has_alt_text(self):
        for tag in re.findall(r"<img[^>]*>", self.page):
            self.assertRegex(tag, r'alt="[^"]{10,}"')

    def test_the_kit_list_is_complete(self):
        kit = self.page.split("## Appendix B: ")[1].split("## Adding a part")[0]
        self.assertEqual(len(re.findall(r"^- \d+ × ", kit, re.M)), 54)      # six pages of nine in the manual

    def test_every_day_with_a_lesson_is_listed(self):
        for day in sorted(d for d in os.listdir(ROOT) if re.fullmatch(r"day\d\d", d)):
            self.assertIn(f"### Day {int(day[3:])}: ", self.page)


if __name__ == "__main__":
    unittest.main()
