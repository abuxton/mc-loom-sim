"""The website: pages are current, their links and pictures exist, and step numbers match the lessons."""
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "web"))
import build  # noqa: E402

VOID = {"meta", "link", "img", "br"}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.addresses, self.alts, self.open, self.wrong = [], [], [], [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in VOID:
            self.open.append(tag)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        self.addresses += [attrs[k] for k in ("href", "src") if k in attrs]
        if tag == "img":
            self.alts.append(attrs.get("alt"))

    def handle_endtag(self, tag):
        if not self.open or self.open.pop() != tag:
            self.wrong.append((tag, self.getpos()))


class Site(unittest.TestCase):
    days = sorted(d.parent.name for d in ROOT.glob("day[0-9][0-9]/teach.sh"))
    paths = [ROOT / "index.html"] + [ROOT / d / "index.html" for d in days]

    def test_pages_are_up_to_date(self):
        for path, text in build.pages():
            self.assertEqual(path.read_text(encoding="utf-8"), text, f"{path}: run make site")

    def test_tags_are_closed_and_pictures_described(self):
        for path in self.paths:
            page = Page(path)
            self.assertEqual((page.wrong, page.open), ([], []), path)
            if path.parent != ROOT:
                self.assertTrue(all(page.alts), path)

    def test_every_link_goes_somewhere(self):
        for path in self.paths:
            page = Page(path)
            for url in page.addresses:
                with self.subTest(page=str(path), url=url):
                    if url.startswith("#"):
                        self.assertIn(url[1:], page.ids)
                    elif m := re.match(re.escape(build.REPO) + r"/(?:blob|tree)/main/([^#]+)", url):
                        self.assertTrue((ROOT / m[1]).exists())
                    elif not url.startswith("https://") and not url.startswith("http://"):
                        target = path.parent / url
                        self.assertTrue((target / "index.html").exists() if url.endswith("/") else target.is_file())

    def test_pictures_are_on_the_step_they_are_numbered_for(self):
        for day in self.days:
            text = (ROOT / day / "index.html").read_text(encoding="utf-8")
            for part in text.split('<section class="step" id="step-')[1:]:
                part = part.split("</section>")[0]
                for n in re.findall(r'<img src="\.\./docs/wiring/day\d\d-step(\d+)\.svg', part):
                    self.assertEqual(int(n), int(part.split('"')[0]), day)

    def test_no_markdown_is_left(self):
        for path in self.paths:
            text = re.sub(r"<pre.*?</pre>", "", path.read_text(encoding="utf-8"), flags=re.S)
            self.assertNotRegex(text, r"(?m)^(<p>)?#+ |\]\(|\*\*|^(<p>)?\|")

    def test_no_terminal_keys_are_left(self):
        for path in self.paths:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"\[[rmsq]\]|--from|--dry-run|Picture: open")


if __name__ == "__main__":
    unittest.main()
