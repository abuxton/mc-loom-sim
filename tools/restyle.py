#!/usr/bin/env python3
"""Draw website versions of the loom diagrams: themed, with hoverable wires.

The day files stay as they are. This stacks them like tools/wiring.py does,
lays the theme in website/loom-theme.yaml over the result (colours, font,
pictures of the parts), renders it with WireViz and tags every wire in the
SVG so website/docs/assets/loom.js can light a wire up on hover or tap.

    python tools/restyle.py --day 1                       # -> dayNN-styled.svg
    python tools/restyle.py --day 1 --plain               # -> dayNN-plain.svg (as `make wiring` draws it)
    python tools/restyle.py --day 1 --extra website/samples/preview-indicators.yaml --name preview

Needs the .venv from `make venv` (WireViz, PyYAML) and Graphviz.
"""
import argparse
import copy
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wiring  # noqa: E402  (merge_days, day_files, HIGHLIGHT)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEBSITE = os.path.join(ROOT, "website")
OUT = os.path.join(WEBSITE, "docs", "assets", "diagrams")

COLOR_NAMES = {"BK": "black", "WH": "white", "GY": "grey", "PK": "pink", "RD": "red", "OG": "orange",
               "YE": "yellow", "GN": "green", "TQ": "turquoise", "BU": "blue", "VT": "violet",
               "BN": "brown", "SR": "silver", "GD": "gold"}


def apply_theme(doc, theme):
    """Return a copy of a merged WireViz document with the website theme laid over it."""
    doc = copy.deepcopy(doc)
    doc["options"] = {**theme.get("options", {}), **doc.get("options", {})}
    parts = theme.get("parts", {})
    for section in ("connectors", "cables"):
        for name, part in doc.get(section, {}).items():
            new = part.pop("bgcolor", None) == wiring.HIGHLIGHT
            style = copy.deepcopy(parts.get(name, {}))
            image = style.pop("image", None)
            part.update(style)
            part["bgcolor_title"] = theme["new_title"] if new else theme["title"]
            if image and "image" not in part:
                image["src"] = os.path.join(WEBSITE, image["src"])
                part["image"] = image
    return doc


def wire_info(doc):
    """{(cable, wire number): "colour: from → to"} for the hover labels."""
    def expand(items):
        out = []
        for item in items if isinstance(items, list) else [items]:
            m = re.fullmatch(r"(\d+)-(\d+)", str(item))
            out.extend(range(int(m.group(1)), int(m.group(2)) + 1) if m else [item])
        return out

    def label(name, pin):
        part = doc["connectors"][name]
        pins, labels = wiring._pins(part)
        return f"{name} {labels[pins.index(pin)]}" if pin in pins and labels else f"{name} {pin}"

    info = {}
    for conn in doc.get("connections", []):
        names = [next(iter(d)) for d in conn]
        lists = [expand(d[n]) for d, n in zip(conn, names)]
        for i, name in enumerate(names):
            if name not in doc.get("cables", {}):
                continue
            colors = doc["cables"][name].get("colors", [])
            for k, wire in enumerate(lists[i]):
                ends = [label(names[j], lists[j][k]) for j in (i - 1, i + 1) if 0 <= j < len(names)]
                colour = COLOR_NAMES.get(colors[wire - 1], colors[wire - 1]) if wire <= len(colors) else ""
                info[(name, wire)] = f"{name} wire {wire} ({colour}): {' → '.join(ends)}"
    return info


def render(doc, name, hover=True):
    """Render doc to OUT/name.svg, tagging each wire's edges with class="wire" and data-wire."""
    import graphviz
    from wireviz import wireviz as wv

    info = wire_info(doc)
    original_edge = graphviz.Graph.edge

    def edge(self, tail, head, *args, **attrs):
        m = re.search(r"^([^:]+):w(\d+):[ew]$", head) or re.search(r"^([^:]+):w(\d+):[ew]$", tail)
        if hover and m:
            key = f"{m.group(1)}-{m.group(2)}"
            attrs["id"] = f"{name}-{key}-{'in' if m.string == head else 'out'}"
            attrs["class"] = f"wire w-{key}"
            attrs["tooltip"] = info.get((m.group(1), int(m.group(2))), key)
        return original_edge(self, tail, head, *args, **attrs)

    graphviz.Graph.edge = edge
    try:
        os.makedirs(OUT, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            wv.parse(doc, output_formats=("svg",), output_dir=tmp, output_name=name)
            with open(os.path.join(tmp, f"{name}.svg")) as f:
                svg = f.read()
    finally:
        graphviz.Graph.edge = original_edge
    if hover:
        svg = add_hit_paths(svg)
    path = os.path.join(OUT, f"{name}.svg")
    with open(path, "w") as f:
        f.write(svg)
    print(f"drew {os.path.relpath(path, ROOT)}")


def add_hit_paths(svg):
    """Give every wire a wide invisible stroke, so it's easy to hover or tap on a phone."""
    def repl(m):
        group, d = m.group(0), m.group(2)
        hit = f'<path class="hit" d="{d}" fill="none" stroke="transparent" stroke-width="14"/>'
        return group.replace("<path ", hit + "<path ", 1)
    # graphviz wraps an edge with a tooltip in <a>; keep the hit path inside the same group
    return re.sub(r'<g id="[^"]+" class="edge wire [^"]+">(.*?)<path [^>]*?d="([^"]+)"', repl, svg, flags=re.S)


def main(argv=None):
    import yaml

    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--day", type=int, required=True, help="stack days 1..DAY")
    p.add_argument("--extra", help="a sample YAML stacked on top, as if it were the next day")
    p.add_argument("--name", help="output name (default dayNN)")
    p.add_argument("--plain", action="store_true", help="no theme or hover: as `make wiring` draws it")
    a = p.parse_args(argv)

    files = [(n, path) for n, path in wiring.day_files() if n <= a.day]
    days = []
    for _, path in files:
        with open(path) as f:
            days.append(yaml.safe_load(f) or {})
    numbers = [n for n, _ in files]
    if a.extra:
        with open(a.extra) as f:
            days.append(yaml.safe_load(f) or {})
        numbers.append(a.day + 1)
    doc = wiring.merge_days(days, numbers)
    name = f"{a.name or f'day{a.day:02d}'}-{'plain' if a.plain else 'styled'}"
    if a.plain:
        render(doc, name, hover=False)
        return
    with open(os.path.join(WEBSITE, "loom-theme.yaml")) as f:
        theme = yaml.safe_load(f)
    render(apply_theme(doc, theme), name)


if __name__ == "__main__":
    main()
