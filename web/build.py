#!/usr/bin/env python3
"""Build the website: a home page, and a step-by-step page for each day.

    python3 web/build.py            write index.html and dayNN/index.html
    python3 web/build.py --check    write nothing; fail if a page is out of date

The words, steps and commands come from each day's teach.sh and README.md, so
change those and build again. Only what has to differ on a web page is here, in
ON_THE_PAGE. Needs Python 3.9 or later and bash, nothing else.
"""
import html
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/abuxton/mc-loom-sim"

# Steps that publish this repository. They come at the end of a lesson, so leaving
# them out doesn't move the numbers that other steps refer to.
LEFT_OUT = re.compile(r"^(Where the repo stands|Check you're logged in to GitHub|Check the GitHub repo|Push and tag Day \d+)$")

# Words that only make sense in the terminal lesson.
ON_THE_PAGE = {
    "How these lessons work": "Every step explains itself first, and nothing here runs by itself. Where there's a command, copy it into a terminal in your copy of the repository.\n\n"
    "The same lesson runs in the terminal too, and can run the commands for you: ./day01/teach.sh",
    "On an iPad?": "Read it here. The two kit checks that come next need no tools either. Do the command steps at a computer: an iPad can't upload to the Mega.",
}
TERMINAL_WORDS = [
    (r"Press \[r\] and it opens", "Run this and it opens"),
    (r"Press \[r\] and", "Run this and"),
    (r"before you press \[r\]", "before you run it"),
    (r"use \[m\] and run it yourself", "run it"),
    (r"(run '[^']+') with \[m\] and", r"\1 and"),
    (r"come back with --from (\d+)", r"come back to step \1"),
    (r"\./day\d\d/teach\.sh --from (\d+)", r"step \1"),
]


def steps_of(day):
    """Run a copy of teach.sh with a stand-in framework that writes its steps down."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "lib").mkdir()
        (tmp / "lib/loom.sh").touch()
        (tmp / "lib/do-nothing.sh").write_text(
            "say() { printf '%s\\0' \"$@\"; }\n"
            "guide() { say guide \"$2\" \"$3\" ''; }\n"
            "explain() { say explain \"$1\" \"$2\" ''; }\n"
            "manual() { say manual \"$1\" \"$2\" ''; }\n"
            "cmd() { say cmd \"$1\" \"$2\" \"$3\"; }\n"
            "dn_main() { say about \"$DN_TITLE\" \"$DN_DESC\" ''; dn_steps; }\n",
            encoding="utf-8",
        )
        script = tmp / day / "teach.sh"
        script.parent.mkdir()
        script.write_bytes((ROOT / day / "teach.sh").read_bytes())
        out = subprocess.run(["bash", str(script)], check=True, capture_output=True).stdout.decode("utf-8")
    fields = out.split("\0")[:-1]
    return [fields[i : i + 4] for i in range(0, len(fields), 4)]


# ── Words to HTML ──────────────────────────────────────────────────────

def lesson_text(text):
    """A line of teach.sh. It's plain text, so only addresses and step numbers become links."""
    text = html.escape(text, quote=False)
    text = re.sub(r"https?://[^\s<]*[^\s<.,)]", lambda m: f'<a href="{m[0]}">{m[0]}</a>', text)
    return re.sub(r"\b([Ss]tep) (\d+)\b", r'<a href="#step-\2">\1 \2</a>', text)


def readme_text(text, day=""):
    """A line of README Markdown, as far as these READMEs use it."""
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{html.escape(address(m[2], day))}">{m[1]}</a>', text)


def address(url, day):
    """Where a README's link goes from the website: a day's page, or the file on GitHub."""
    if re.match(r"https?:|#", url):
        return url
    path = posixpath.normpath(posixpath.join(day, url))
    if m := re.fullmatch(r"(day\d\d)/README\.md", path):
        return f"../{m[1]}/" if day else f"{m[1]}/"
    return f"{REPO}/blob/main/{path}"


def blocks(text, inline):
    """Paragraphs, nested bullets, numbered lists and commands on a line of their own."""
    out, lists = [], []          # lists: (indent, tag) of each list that's open

    def close(indent=-1):
        while lists and lists[-1][0] > indent:
            out.append(f"</li></{lists.pop()[1]}>")

    for para in re.split(r"\n\s*\n", text.strip("\n")):
        words = []

        def flush():
            if words:
                out.append("<p>" + "<br>\n".join(words) + "</p>")
                words.clear()

        for line in para.split("\n"):
            item = re.match(r"( *)(-|\d+\.) (.*)", line)
            if item:
                flush()
                indent, tag = len(item[1]), "ul" if item[2] == "-" else "ol"
                close(indent)
                if lists and lists[-1][0] == indent:
                    out.append("</li>")
                else:
                    lists.append((indent, tag))
                    out.append(f"<{tag}>")
                out.append("<li>" + inline(item[3]))
            elif lists and line.startswith("  "):
                out.append("<br>" + inline(line.strip()))
            else:
                close()
                if re.match(r"\./|\. lib/", line):
                    flush()
                    out.append(shell(line))
                else:
                    words.append(inline(line))
        flush()
        close()
    return "\n".join(out)


def table(lines, inline):
    rows = [[c.strip() for c in line.strip("| \n").split("|")] for line in lines]
    head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
    body = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
    return f'<div class="wide"><table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{body}\n</tbody></table></div>'


def markdown(text, day):
    """A README section: the blocks above, and tables."""
    inline = lambda t: readme_text(t, day)
    out = []
    for para in re.split(r"\n\s*\n", text.strip()):
        if para.startswith("### "):
            out.append(f"<h3>{inline(para[4:])}</h3>")
        else:
            out.append(table(para.splitlines(), inline) if para.startswith("|") else blocks(para, inline))
    return "\n".join(out)


def shell(command):
    return f'<div class="shell"><pre>{html.escape(command, quote=False)}</pre><button type="button" class="copy" hidden>Copy</button></div>'


def picture(path, alt, up="../", lazy=True):
    """A wiring picture that opens full size. Its shape comes from the file, so the page doesn't jump."""
    size = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', (ROOT / path).read_text(encoding="utf-8"))
    w, h = (round(float(n)) for n in size.groups())
    img = f'<img src="{up}{path}" width="{w}" height="{h}" alt="{html.escape(alt)}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}>'
    return f'<figure><a href="{up}{path}">{img}</a><figcaption>Select the picture to see it full size.</figcaption></figure>'


# ── A day ──────────────────────────────────────────────────────────────

def read_day(day):
    readme = (ROOT / day / "README.md").read_text(encoding="utf-8")
    number, title = re.match(r"# Day (\d+) – (.+)", readme).groups()
    top = readme.split("\n", 1)[1].split("```")[0]
    bench = readme.split("## What's on the bench today\n")[1].split("\n## ")[0]
    alts = {posixpath.normpath(posixpath.join(day, p)): alt for alt, p in re.findall(r"!\[([^\]]+)\]\(([^)]+\.svg)\)", readme)}
    working = readme.split("\n## Breaking it on purpose")[0]
    cover = [posixpath.normpath(posixpath.join(day, p)) for p in re.findall(r"!\[[^\]]+\]\(([^)]+\.svg)\)", working)][-1]
    about, *steps = steps_of(day)
    virtual = (f'<p>No parts? <a href="{REPO}/blob/main/{day}/README.md#try-it-without-the-bench">The day\'s virtual bench</a> is made to open in '
               'Velxio, a simulator that runs in the browser. It hasn\'t been tried there yet.</p>\n') if "\n## Try it without the bench\n" in readme else ""
    return {"day": day, "number": number, "title": title, "intro": markdown(top, day), "bench": markdown(bench, day),
            "summary": about[2].split("\n")[0], "alts": alts, "virtual": virtual, "cover": cover, "steps": steps}


def step_section(info, n, step):
    kind, title, text, command = step
    day = info["day"]
    if kind == "guide":
        body = (f'<p>Read the whole lesson through first if you like: <strong>Show all</strong> puts every step on one page. '
                f'<a href="{REPO}/blob/main/{day}/README.md">The day\'s guide</a> on GitHub has the wiring tables too.</p>\n'
                f'{info["virtual"]}'
                f'<h3>What\'s on the bench today</h3>\n{info["bench"]}')
        return section(n, "Before you start", body)
    text = ON_THE_PAGE.get(title, text)
    for old, new in TERMINAL_WORDS:
        text = re.sub(old, new, text)
    pictures = re.findall(r"docs/wiring/[\w-]+\.svg", text + " " + command)
    text = re.sub(r"^- Picture: open \S+\n?", "", text, flags=re.M)
    body = blocks(text, lesson_text)
    if kind == "cmd":
        body += "\n" + shell(command)
        files = re.fullmatch(r"cat ((?:[\w./-]+ ?)+)", command)
        for name in files[1].split() if files else []:
            code = html.escape((ROOT / name).read_text(encoding="utf-8"), quote=False)
            body += f'\n<details open><summary><code>{name}</code></summary><pre class="listing">{code}</pre></details>'
        if m := re.search(r"loom_upload (\S+)", command):
            body += f'\n<p class="credit"><a href="{REPO}/tree/main/{m[1]}">See this sketch on GitHub</a></p>'
    for path in pictures:
        alt = info["alts"].get(path, f"Day {info['number']}'s wiring diagram: every wire, pin by pin")
        body += "\n" + picture(path, alt)
    return section(n, title, body)


def section(n, title, body):
    return f'<section class="step" id="step-{n}">\n<h2><span class="n">{n}</span> {html.escape(title, quote=False)}</h2>\n{body}\n</section>'


HEAD = """<!DOCTYPE html>
<html lang="en-GB">
<!-- Built by web/build.py. Do not edit by hand. -->
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="{up}web/style.css">
<link rel="stylesheet" href="{up}web/lesson.css">
</head>
"""

WARNING = ("This is a teaching model. Everything runs at 5V on the desk. It isn't a wiring guide for a real motorcycle, "
           "and nothing here is road-legal advice.")


def day_page(info, before, after):
    steps = [step_section(info, n, s) for n, s in enumerate(info["steps"], 1) if not LEFT_OUT.match(s[1])]
    link = lambda d: f'<a href="../{d["day"]}/">Day {d["number"]}: {html.escape(d["title"], quote=False)}</a>' if d else "<span></span>"
    walk = '<button type="button" class="back">Back</button>{}<button type="button" class="next">Next</button>'
    middle = '<span class="where" role="status"></span><button type="button" class="all">Show all</button>'
    title = html.escape(info["title"], quote=False)
    return HEAD.format(title=f'Day {info["number"]} · {title}', description=html.escape(info["summary"]), up="../") + f"""<body class="lesson">
<main>
<header class="lesson">
<div class="kicker"><a href="../">mc-loom-sim</a> · Day {info["number"]}</div>
<h1>{title}</h1>
{info["intro"]}
</header>
<div class="warn">{WARNING}</div>
<div class="walk" hidden>{walk.format(middle)}</div>
{chr(10).join(steps)}
<div class="walk walk-end" hidden>{walk.format("")}</div>
<p class="credit"><a href="{REPO}/tree/main/{info["day"]}">This day's guide, sketches and terminal lesson</a> are on GitHub.</p>
<nav class="course" aria-label="Days">{link(before)}<a href="../">All days</a>{link(after)}</nav>
</main>
<script type="module" src="../web/lesson.js"></script>
</body>
</html>
"""


# ── The home page ──────────────────────────────────────────────────────

def home_page(days):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    story = [p for p in readme.split("\n## ")[0].split("\n\n")[1:] if not p.lstrip().startswith(("[![", ">", "**Read it as a website"))]
    planned = re.findall(r"^\| (\d+) \| ([^|\n]+?) \|$", readme.split("\n## The days\n")[1].split("\n### ")[0], re.M)

    def card(d):
        title = html.escape(d["title"], quote=False)
        w, h = re.search(r'<img [^>]*width="(\d+)" height="(\d+)"', picture(d["cover"], "")).groups()
        return f"""<article class="card">
<img src="{d["cover"]}" width="{w}" height="{h}" alt="" loading="lazy">
<h3><a href="{d["day"]}/">Day {d["number"]}: {title}</a></h3>
<p class="summary">{html.escape(d["summary"], quote=False)}</p>
</article>"""

    return HEAD.format(title="mc-loom-sim: a motorcycle wiring loom on the desk",
                       description="A motorcycle wiring loom modelled on an Arduino Mega, built and explained one day at a time.", up="") + f"""<body class="board">
<main>
<header class="lesson">
<div class="kicker">Arduino Mega · motorcycle electrics · {len(days)} lessons so far</div>
<h1>A motorcycle wiring loom on the desk</h1>
{markdown(chr(10).join(p + chr(10) for p in story), "")}
</header>
<div class="warn">{WARNING}</div>
<section class="board-group">
<h2>The days so far</h2>
<div class="cards">
{chr(10).join(map(card, days))}
</div>
</section>
<section class="board-group">
<h2>Still to come</h2>
<ul class="planned">
{chr(10).join(f"<li><span>Day {n}</span> {readme_text(t)}</li>" for n, t in planned)}
</ul>
</section>
<section class="board-group">
<h2>Look things up</h2>
<ul>
<li><a href="{REPO}/blob/main/docs/parts.md">Parts list</a>: a picture of every part, and which day needs it</li>
<li><a href="{REPO}/blob/main/docs/wiring/pin-map.md">Pin map</a>: every pin on the Mega</li>
<li><a href="{REPO}">The repository</a>: sketches, tests and the terminal lessons</li>
</ul>
</section>
</main>
</body>
</html>
"""


def pages():
    days = [read_day(d.parent.name) for d in sorted(ROOT.glob("day[0-9][0-9]/teach.sh"))]
    yield ROOT / "index.html", home_page(days)
    for i, info in enumerate(days):
        yield ROOT / info["day"] / "index.html", day_page(info, days[i - 1] if i else None, days[i + 1] if i + 1 < len(days) else None)


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    stale = []
    for path, text in pages():
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        stale.append(str(path.relative_to(ROOT)))
        if not check:
            path.write_text(text, encoding="utf-8")
    if check and stale:
        sys.exit("Out of date, run make site:\n  " + "\n  ".join(stale))
    print("Up to date" if not stale else "Wrote " + ", ".join(stale))


if __name__ == "__main__":
    main()
