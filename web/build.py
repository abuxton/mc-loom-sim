#!/usr/bin/env python3
"""Build the website: a home page, and a step-by-step page for each day.

    python3 web/build.py            write index.html, dayNN/index.html and web/bench/
    python3 web/build.py --check    write nothing; fail if a page is out of date

The words, steps and commands come from each day's teach.sh and README.md, so
change those and build again. Only what has to differ on a web page is here, in
ON_THE_PAGE, and what differs in the simulator is in simulator.py. The simulator's
wiring comes from tools/breadboard.py, through bench.py. Needs Python 3.9 or later and bash, nothing else.
"""
import html
import json
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "theme")]
import bench  # noqa: E402
import blog_theme  # noqa: E402
import simulator  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/abuxton/mc-loom-sim"
SITE = "Loom sim"        # its name in the blog's menu
LESSONS_FILE = ROOT / "web/lessons.json"      # each lesson's date and status, for its card

# Steps that publish this repository. They come at the end of a lesson, so leaving
# them out doesn't move the numbers that other steps refer to.
LEFT_OUT = re.compile(r"^(Where the repo stands|Check you're logged in to GitHub|Check the GitHub repo|Push and tag Day \d+)$")

# Words that only make sense in the terminal lesson.
ON_THE_PAGE = {
    "How these lessons work": "Every step explains itself first, and nothing runs by itself. Where there's a command, copy it into a terminal in your copy of the repository.\n\n"
    "The same lesson runs in the terminal too, and can run the commands for you: ./day01/teach.sh",
    "On an iPad?": "Read it here. The two kit checks that come next need no tools either. Do the command steps at a computer: an iPad can't upload to the Mega. The simulator works on an iPad, though.",
}
TERMINAL_WORDS = [
    (r"Press \[r\] and it opens", "Run this and it opens"),
    (r"Press \[r\] and", "Run this and"),
    (r"before you press \[r\]", "before you run it"),
    (r"use \[m\] and run it yourself", "run it"),
    (r"(run '[^']+') with \[m\] and", r"\1 and"),
    (r"come back with --from (\d+)", r"come back to step \1"),
    (r"\./day\d\d/teach\.sh --from (\d+)", r"step \1"),
    (r"(step \d+)'s upload again", r"\1 again"),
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

def lesson_text(text, steps):
    """A line of teach.sh. It's plain text, so only addresses and step numbers become links.

    The page numbers its steps differently for the simulator, so a link says the step's title."""
    text = html.escape(text, quote=False)
    text = re.sub(r"https?://[^\s<]*[^\s<.,)]", lambda m: f'<a href="{m[0]}">{m[0]}</a>', text)
    return re.sub(r"\bstep (\d+)\b", lambda m: f'“<a href="#step-{m[1]}">{html.escape(steps[int(m[1]) - 1][1], quote=False)}</a>”', text)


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
    bench_list = readme.split("## What's on the bench today\n")[1].split("\n## ")[0].split("\n### ")[0]
    parts = re.findall(r"^\| ([^|]+?) +\| ", bench_list, re.M)[1:] or re.findall(r"^- (.+)", bench_list, re.M)
    alts = {posixpath.normpath(posixpath.join(day, p)): alt for alt, p in re.findall(r"!\[([^\]]+)\]\(([^)]+\.svg)\)", readme)}
    working = readme.split("\n## Breaking it on purpose")[0]
    cover = [posixpath.normpath(posixpath.join(day, p)) for p in re.findall(r"!\[[^\]]+\]\(([^)]+\.svg)\)", working)][-1]
    about, *steps = steps_of(day)
    # The summary, without its sentences about which steps need what: those are the terminal's numbers.
    summary = re.sub(r" Steps \d+ to \d+ .*$", "", about[2].split("\n")[0])
    return {"day": day, "number": number, "title": title, "summary": summary, "parts": [re.sub(r"^(?!LED|Mega|MB|Day|Geee|ELE)[A-Z]", lambda m: m[0].lower(), re.split(r",| \(| and its| with ", p)[0]) for p in parts],
            "alts": alts, "cover": cover, "steps": steps, "virtual": "\n## Try it without the bench\n" in readme,
            "sim": simulator.STEPS.get(day, {})}


def lesson_step(info, step):
    """A step as teach.sh has it: its words, its command and its pictures."""
    kind, title, text, command = step
    for old, new in TERMINAL_WORDS:
        text = re.sub(old, new, text)
    pictures = re.findall(r"docs/wiring/[\w-]+\.svg", text + " " + command)
    text = re.sub(r"^- Picture: open \S+\n?", "", text, flags=re.M)
    body = blocks(text, lambda t: lesson_text(t, info["steps"]))
    if kind == "cmd":
        files = re.fullmatch(r"cat ((?:[\w./-]+ ?)+)", command)
        for name in files[1].split() if files else []:
            code = html.escape((ROOT / name).read_text(encoding="utf-8"), quote=False)
            body += f'\n<details open><summary><code>{name}</code></summary><pre class="listing">{code}</pre></details>'
        body += "\n" + (f'<div data-in="real">{shell(command)}</div>' if files else shell(command))
        if m := re.search(r"loom_upload (\S+)", command):
            body += f'\n<p class="credit"><a href="{REPO}/tree/main/{m[1]}">See this sketch on GitHub</a></p>'
    for path in pictures:
        body += "\n" + picture(path, info["alts"].get(path, f"Day {info['number']}'s wiring diagram: every wire, pin by pin"))
    return body


def sim_step(info, step):
    """A step as the simulator has it."""
    other = info["sim"][step[1]]
    body = blocks(other["text"], lambda t: lesson_text(t, info["steps"]))
    if other.get("built"):
        # Every step that puts a part or a wire in.
        items = "".join(f"<li><strong>{html.escape(s[1], quote=False)}</strong>{lesson_step(info, s)}</li>" for s in info["steps"]
                        if s[0] == "manual" and s[1] not in info["sim"] and re.match(r"Wire|Fit|Set|Take|Earth|Feed", s[1]))
        body += f'\n<details><summary>How to build it on a real breadboard</summary><ol class="steps">{items}</ol></details>'
    if "needs" in other:
        sketch, path = other["needs"]
        body += (f'\n<p class="needs">This step uses <code>{file_name(path)}</code>. '
                 f'<button type="button" class="run" data-sketch="{sketch}" data-name="{file_name(path)}">Run it</button></p>')
    for words, part in other.get("pull", []):
        body += f'\n<p><button type="button" class="fault" data-part="{part}" aria-pressed="false">{words}</button></p>'
    if "run" in other:
        body += "\n" + sketch_box(*other["run"])
    return body


def file_name(path):
    """The sketch's own name. A day's copy of the controller has the day in front."""
    return re.sub(r"^day\d\d-", "", Path(path).name)


def sketch_box(sketch, path):
    name, code = file_name(path), (ROOT / path).read_text(encoding="utf-8")
    return (f'<div class="code"><div class="code-bar"><span><a href="{REPO}/blob/main/{path}">{name}</a></span>'
            f'<button type="button" class="run" data-sketch="{sketch}" data-name="{name}">Run</button></div>'
            f'<textarea rows="{min(code.count(chr(10)) + 1, 26)}" readonly spellcheck="false" aria-label="{name}">\n{html.escape(code)}</textarea></div>\n'
            '<p class="credit">A Mega only runs compiled sketches, so you can read this one here but not change it.</p>')


def page_steps(info):
    """Every section: for both, for the simulator only, or for a real Mega only."""
    out, sim = [], info["sim"]
    for n, step in enumerate(info["steps"], 1):
        kind, title, _, command = step
        if kind == "guide" or LEFT_OUT.match(title):
            continue
        reading = kind == "cmd" and re.match(r"cat firmware/", command)
        both = (kind == "explain" and title not in simulator.REAL_ONLY or reading) and title not in sim
        real = [kind, title, ON_THE_PAGE.get(title, step[2]), command]
        if title in sim:
            out.append(section(f"sim-{n}", sim[title].get("title", title), sim_step(info, step), "sim"))
        out.append(section(f"step-{n}", title, lesson_step(info, real), "both" if both else "real"))
    return out


def section(name, title, body, where):
    return f'<section class="step" id="{name}" data-in="{where}">\n<h2>{html.escape(title, quote=False)}</h2>\n{body}\n</section>'


HEAD = """<!DOCTYPE html>
<html lang="en-GB">
<!-- Built by web/build.py. Do not edit by hand. -->
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
{icon}
<link rel="stylesheet" href="{up}web/theme/style.css">
<link rel="stylesheet" href="{up}web/lesson.css">{more}
</head>
"""


def head(title, description, up="", more=""):
    return HEAD.format(title=title, description=description, up=up, more=more, icon=blog_theme.ICON)


WARNING = ("This is a teaching model. Everything runs at 5V on the desk. It isn't a wiring guide for a real motorcycle, "
           "and nothing here is road-legal advice.")


CREDIT = ('<p class="credit">The Mega on this page is simulated by <a href="https://github.com/davidmonterocrespo24/velxio">Velxio</a>\'s open-source simulator, running the sketches as compiled for a real one. '
          f'The player is free software under the AGPL 3.0: <a href="{REPO}/tree/main/web/player">get its source and licences</a>. It has no warranty.</p>')


def day_page(info, before, after):
    day, number = info["day"], info["number"]
    title = html.escape(info["title"], quote=False)
    link = lambda d: f'<a href="../{d["day"]}/">Day {d["number"]}: {html.escape(d["title"], quote=False)}</a>' if d else "<span></span>"
    config = json.dumps({"bench": f"../web/bench/{day}.json", "sketches": "../web/player/sketches/"})
    velxio = (f' The bench is also <a href="{REPO}/blob/main/{day}/README.md#try-it-without-the-bench">made to open in Velxio itself</a>, though it hasn\'t been tried there yet.'
              if info["virtual"] else "")
    return head(title=f"Day {number} · {title}", description=html.escape(info["summary"]), up="../", more='\n<link rel="stylesheet" href="../web/player/built/player.css">') + f"""<body class="lesson" data-mode="sim">
{blog_theme.frame(SITE, "../", "../web/theme", [(f"Day {number}: {info['title']}", None)])}
<main>
<header class="lesson">
<div class="kicker">Day {number}</div>
<h1>{title}</h1>
<p class="lede">{html.escape(info["summary"], quote=False)}</p>
<p class="facts"><strong>On the bench:</strong> {readme_text(", ".join(info["parts"]))}<br>
<strong>Guide:</strong> <a href="{REPO}/blob/main/{day}/README.md">Day {number}'s README</a>, with the wiring tables and the theory</p>
</header>
<div class="modes" role="group" aria-label="What are you using?" hidden><button type="button" data-mode="sim">Simulator</button><button type="button" data-mode="real">My own Mega</button></div>
<div class="note" data-in="real">The commands run from a copy of <a href="{REPO}">the repository</a>, on a Mac or Linux. The same lesson runs in a terminal there too: <code>./{day}/teach.sh</code></div>
<noscript><div class="warn">The simulator and the Next button need JavaScript. Every step is below, for the simulator and for a real Mega.</div></noscript>
<div class="desk">
<div class="steps-pane">
<div class="walk" hidden><button type="button" class="back">Back</button><span class="where" role="status"></span><button type="button" class="all">Show all</button><button type="button" class="next">Next</button></div>
{chr(10).join(page_steps(info))}
<div class="walk walk-end" hidden><button type="button" class="back">Back</button><button type="button" class="next">Next</button></div>
</div>
<aside class="bench" data-in="sim" aria-label="The simulated Mega"><div id="mega"></div></aside>
</div>
<p class="credit"><a href="{REPO}/tree/main/{day}">This day's guide, sketches and terminal lesson</a> are on GitHub.{velxio}</p>
{CREDIT}
<p class="credit">{WARNING}</p>
<nav class="course" aria-label="Days">{link(before)}<a href="../">All days</a>{link(after)}</nav>
</main>
<script type="application/json" id="bench">{config}</script>
<script type="module" src="../web/lesson.js"></script>
</body>
</html>
"""


# ── The home page ──────────────────────────────────────────────────────

def home_page(days, record):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    story = [p for p in readme.split("\n## ")[0].split("\n\n")[1:] if not p.lstrip().startswith(("[![", ">", "**Read it as a website"))]
    planned = re.findall(r"^\| (\d+) \| ([^|\n]+?) \|$", readme.split("\n## The days\n")[1].split("\n### ")[0], re.M)

    def card(d):
        title = html.escape(d["title"], quote=False)
        w, h = re.search(r'<img [^>]*width="(\d+)" height="(\d+)"', picture(d["cover"], "")).groups()
        return f"""<article class="card pictured">
<a class="cover" href="{d["day"]}/" tabindex="-1" aria-hidden="true"><img src="{d["cover"]}" width="{w}" height="{h}" alt="" loading="lazy"></a>
<div class="about">
<h3><a href="{d["day"]}/">Day {d["number"]}: {title}</a></h3>
<p class="summary">{html.escape(d["summary"], quote=False)}</p>
<div class="meta">{blog_theme.month(record[d["day"]]["date"])}<span class="badge">In your browser</span></div>
</div>
{blog_theme.banner(record[d["day"]]["status"])}
</article>"""

    return head(title="A motorcycle wiring loom on the desk | Opinions of a Shadow Engineer!",
                       description="A motorcycle wiring loom modelled on an Arduino Mega, built and explained one day at a time.") + f"""<body class="board">
{blog_theme.frame(SITE, "./", "web/theme")}
<main>
<header class="lesson">
<div class="kicker">Arduino Mega · motorcycle electrics · {len(days)} lessons so far</div>
<h1>A motorcycle wiring loom on the desk</h1>
{markdown(chr(10).join(p + chr(10) for p in story), "")}
</header>
<p>Each lesson has a working Mega on the page, wired to that day's bench, so you can do it with no kit at all. Read a step, press Run, then pull a wire out and see what stops. If you have the parts, every lesson also has the wiring and commands for your own Mega.</p>
<div class="warn">{WARNING}</div>
<section class="board-group">
<h2>The days so far</h2>
<div class="cards pictures">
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
{CREDIT.replace("on this page", "in each lesson")}
</main>
</body>
</html>
"""


def pages():
    days = [read_day(d.parent.name) for d in sorted(ROOT.glob("day[0-9][0-9]/teach.sh"))]
    record = blog_theme.lessons(ROOT, LESSONS_FILE, {d["day"]: ROOT / d["day"] for d in days})
    yield LESSONS_FILE, blog_theme.lessons_text(record)
    yield ROOT / "index.html", home_page(days, record)
    for info in days:
        yield ROOT / f"web/bench/{info['day']}.json", json.dumps(bench.bench(int(info["number"])), ensure_ascii=False) + "\n"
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
