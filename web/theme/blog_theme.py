#!/usr/bin/env python3
"""The blog's look for the lesson sites: the sidebar, the breadcrumb, dates and status banners.

The original is in abuxton/dojo, in common/teach/assets/, and dojo's build_board.py uses it there.
pihut-advent and mc-loom-sim have a copy of the kit in web/theme/, and their web/build.py uses that.
To change the look, change it in dojo, then in each of the others:

    python3 web/theme/blog_theme.py update                    take the kit from dojo's main branch
    python3 web/theme/blog_theme.py update --from ../dojo     or from a clone beside this one
    python3 web/theme/blog_theme.py check [--from ../dojo]    is this copy the same as dojo's?

Then build the pages again. Needs Python 3.9 or later, and nothing else.
"""
import argparse
import html
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = "common/teach/assets"                 # where the original is, in dojo
SOURCE = f"https://raw.githubusercontent.com/abuxton/dojo/main/{KIT}"
FILES = ["blog_theme.py", "style.css", "avatar.jpg", "fonts/LICENSE-Lato.txt", "fonts/LICENSE-Source-Sans-3.txt",
         "fonts/lato-latin-400-normal.woff2", "fonts/source-sans-3-latin-400-normal.woff2", "fonts/source-sans-3-latin-400-italic.woff2",
         "fonts/source-sans-3-latin-600-normal.woff2", "fonts/source-sans-3-latin-700-normal.woff2", "fonts/source-sans-3-latin-900-normal.woff2"]

BLOG = "https://blog.abcdevelopment.co.uk/"
ICON = f'<link rel="icon" href="{BLOG}assets/img/favicons/favicon.svg" type="image/svg+xml">'

# The blog's own menu. A site that isn't in it adds itself before About. If the blog's menu changes, change
# it here, and in scripts/index-page.mjs in abuxton/presentations. Every link that leaves
# the site opens in a new tab, so nobody loses the page they were on.
MENU = [
    ("Home (blog)", BLOG, "M3 11l9-8 9 8M5 9.5V20h14V9.5"),
    ("Tags", f"{BLOG}tags/", "M3 4h8l10 10-7 7L3 11zM7.5 8.5h.01"),
    ("Categories", f"{BLOG}categories/", "M4 6h12M4 12h16M4 18h9"),
    ("Archives", f"{BLOG}archives/", "M3 4h18v5H3zM5 9v11h14V9M10 13h4"),
    ("Presentations", f"{BLOG}presentations/", "M3 4h18M5 4v11h14V4M12 15v3M8 21l4-3 4 3"),
    ("Dojo", f"{BLOG}dojo/", "M3 5c6 2 12 2 18 0M4 10h16M7 6.5V21M17 6.5V21"),
    ("About", f"{BLOG}about/", "M12 3a9 9 0 100 18 9 9 0 000-18zM12 11v5M12 8h.01"),
]
LESSONS_ICON = "M12 6c-2-1.6-5-2-9-2v14c4 0 7 .4 9 2 2-1.6 5-2 9-2V4c-4 0-7 .4-9 2zM12 6v14"

STATUS = {"draft": "Draft", "live": "Live", "archived": "Archived"}
MONTHS = "January February March April May June July August September October November December".split()


def frame(site, home, kit, crumbs=()):
    """The sidebar and breadcrumb that go straight after <body>.

    site: this site's name in the menu. home: the address of its index, from this page.
    kit: the address of this folder, from this page. crumbs: (words, address) for each page
    between the index and this one, then (words, None) for this one. None on the index itself."""
    e = html.escape

    def leaves(words):
        return f' target="_blank" rel="noopener" aria-label="{e(words)}, opens in a new tab"'

    def item(name, url, icon):
        extra = leaves(name)
        if name == site:
            url, extra = home, ' aria-current="true"' if crumbs else ' aria-current="page"'
        return f'<a href="{e(url)}"{extra}><svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icon}"></path></svg>{e(name)}</a>'

    items = [item(*m) for m in MENU]
    if site not in [name for name, *_ in MENU]:
        items.insert(-1, item(site, home, LESSONS_ICON))
    trail = [(site, home if crumbs else None), *crumbs]
    trail = '<span aria-hidden="true">›</span>'.join(f'<a href="{e(url)}">{e(words)}</a>' if url else f"<span>{e(words)}</span>" for words, url in trail)
    trail = f'<a href="{BLOG}"{leaves("Home (blog)")}>Home</a><span aria-hidden="true">›</span>{trail}'
    menu = "\n".join(items)
    return f"""<aside class="blog" aria-label="Blog">
<a class="site" href="{BLOG}"{leaves("Opinions of a Shadow Engineer! Back to the blog")}><img src="{e(kit)}/avatar.jpg" alt="" width="112" height="112"><span><strong>Opinions of a Shadow Engineer!</strong><span class="to-blog">Back to the blog</span></span></a>
<p class="tagline">Software. Enablement. The invisible work that matters.</p>
<nav aria-label="Blog menu">
{menu}
</nav>
</aside>
<nav class="breadcrumb" aria-label="Breadcrumb">{trail}</nav>"""


def month(date):
    """The month and year on a card, from "2026-12"."""
    year, number = date.split("-")
    return f'<time datetime="{date}">{MONTHS[int(number) - 1]} {year}</time>'


def banner(status):
    """The banner across a card's corner."""
    return f'<span class="status {status}">{STATUS[status]}</span>'


def first_added(root, path):
    """The month a file or folder was first committed, as "2026-12". This month if it hasn't been yet."""
    log = subprocess.run(["git", "-C", str(root), "log", "--format=%ad", "--date=format:%Y-%m", "--", str(path)],
                         check=True, capture_output=True, text=True).stdout.split()
    if log:
        return log[-1]
    return subprocess.run(["date", "+%Y-%m"], check=True, capture_output=True, text=True).stdout.strip()


def lessons(root, record, paths):
    """What the cards say about each lesson that isn't in its own files: {name: {"date", "status"}}.

    record: a JSON file with an entry for each name in paths. A new lesson gets one from git: the month its
    path was first committed, and live. Change either by hand, such as a status of draft or archived."""
    known = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    out = {name: known.get(name) or {"date": first_added(root, path), "status": "live"} for name, path in paths.items()}
    for name, lesson in out.items():
        if lesson["status"] not in STATUS:
            sys.exit(f"{record}: {name}'s status must be one of {', '.join(STATUS)}")
    return out


def lessons_text(record):
    """The text for that JSON file, a lesson to a line."""
    return "{\n" + ",\n".join(f"  {json.dumps(name)}: {json.dumps(lesson)}" for name, lesson in record.items()) + "\n}\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=["update", "check"])
    ap.add_argument("--from", dest="clone", type=Path, help="a clone of dojo, in place of its main branch on GitHub")
    args = ap.parse_args()
    if HERE.as_posix().endswith(KIT):
        sys.exit("This is the original. Run the copy in pihut-advent or mc-loom-sim.")

    def original(name):
        if args.clone:
            return (args.clone / KIT / name).read_bytes()
        with urllib.request.urlopen(f"{SOURCE}/{name}", timeout=30) as reply:
            return reply.read()

    kit = {name: original(name) for name in FILES}      # all of it, before anything is written
    old = [name for name, data in kit.items() if not (HERE / name).exists() or (HERE / name).read_bytes() != data]
    if args.do == "check":
        sys.exit("Not the same as dojo's:\n  " + "\n  ".join(old) if old else print("The same as dojo's"))
    for name in old:
        (HERE / name).parent.mkdir(parents=True, exist_ok=True)
        (HERE / name).write_bytes(kit[name])
    print("Updated " + ", ".join(old) + ". Now build the pages again." if old else "Already the same as dojo's")


if __name__ == "__main__":
    main()
