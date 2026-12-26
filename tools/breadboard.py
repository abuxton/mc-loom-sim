#!/usr/bin/env python3
"""Draw a day's breadboard, hole for hole, one picture per wiring step.

    python3 tools/breadboard.py      # writes docs/wiring/day02-stepNN.svg

The Mega is Wokwi's artwork (tools/art/). The breadboard and the MB102 power
module are drawn to match the photo in ELEGOO's datasheet: column 63 on the
left, the module on columns 1-13 at the right, + above - on both rail pairs.
Standard library only.

Holes: "a28".."j28" for the columns; "top+28", "top-28", "bot+28", "bot-28" for
the rail hole in line with column 28. Mega pins: "mega:32".
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "wiring")
P = 9.6                                   # hole spacing in px: 0.1 inch, as Wokwi
BX, BY = 30, 340                          # breadboard's top-left corner
BW, BH = 28 + 62 * P, 188
MX, MY = 60, 60                           # Mega's top-left corner
MEGA = {"32": (361, 65.5), "6": (200, 9), "GND": (361, 171.25)}
ROWS = {"top+": 12, "top-": 21.6, "bot+": 165.6, "bot-": 175.2}
ROWS.update({r: 45.6 + i * P for i, r in enumerate("abcde")})
ROWS.update({r: 103.2 + i * P for i, r in enumerate("fghij")})
RED, BLACK, YELLOW, ORANGE = "#d22", "#222", "#e0b000", "#ee7a10"


def split(hole):
    m = re.fullmatch(r"(top[+-]|bot[+-]|[a-j])(\d+)", hole)
    row, col = m[1], int(m[2])
    if not 1 <= col <= 63 or (len(row) > 1 and not (2 <= col <= 60 and (col - 2) % 6 < 5)):
        raise ValueError(f"no such hole: {hole}")
    return row, col


def at(place):
    if place.startswith("mega:"):
        x, y = MEGA[place[5:]]
        return MX + x, MY + y
    row, col = split(place)
    return BX + 14 + (63 - col) * P, BY + ROWS[row]


# ---- the parts ----------------------------------------------------------------

def text(x, y, s, size=8, fill="#222", anchor="middle", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{s}</text>')


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>'


def tag(x, y, s, fill="#222", colour="#fff", size=8):
    w = len(s) * size * 0.58 + 8
    return rect(x - w / 2, y - size * 0.95, w, size * 1.5, fill, 3) + text(x, y + size * 0.15, s, size, colour, weight="bold")


def breadboard():
    out = [rect(BX, BY, BW, BH, "#f6f6f2", 5, 'stroke="#c9c9c2"'), rect(BX + 4, BY + 90, BW - 8, 7, "#e0e0d9")]
    for row, dy, c in (("top+", -6, RED), ("top-", 6, "#2563c9"), ("bot+", -6, RED), ("bot-", 6, "#2563c9")):
        y = BY + ROWS[row] + dy
        out.append(f'<line x1="{BX + 12}" x2="{BX + BW - 8}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="1.2"/>')
        out.append(text(BX + 6, BY + ROWS[row] + 3, row[-1].replace("-", "−"), 9, c, weight="bold"))
    for row in ROWS:
        for col in range(1, 64):
            try:
                x, y = at(f"{row}{col}")
            except ValueError:
                continue
            out.append(rect(x - 2, y - 2, 4, 4, "#444", 0.8))
        if len(row) == 1:
            out.append(text(BX + 5, BY + ROWS[row] + 2, row, 6, "#666"))
    for col in range(15, 64, 5):
        x = at(f"a{col}")[0]
        out += [text(x, BY + 38, col, 6, "#666"), text(x, BY + 154, col, 6, "#666")]
    return "".join(out)


def module(plugged):
    """The MB102, end-on as in ELEGOO's photo: DC-in at the top, USB at the bottom."""
    w, h = 134, 196
    x0, y0 = at("a13")[0] - 6, BY - 4
    X, Y = (lambda f: x0 + f * w), (lambda f: y0 + f * h)
    out = [f'<path d="M{X(0)},{Y(.03)} L{X(.06)},{Y(0)} H{X(1)} V{Y(1)} H{X(.06)} L{X(0)},{Y(.97)} V{Y(.87)} '
           f'L{X(.13)},{Y(.8)} V{Y(.2)} L{X(0)},{Y(.13)} Z" fill="#1b1b1d" stroke="#000"/>']
    # Pins into the rails.
    for row in ("top+", "top-", "bot+", "bot-"):
        y = BY + ROWS[row]
        out += [f'<circle cx="{X(.12)}" cy="{y}" r="3" fill="#ddd"/>',
                text(X(.045), y + 2.5, row[-1].replace("-", "−"), 8, "#fff", weight="bold")]
    # Jumpers: 5V / OFF / 3.3 from top to bottom on both sides; the cap covers two of four pins.
    for top, setting, name in ((.03, 0, "5V"), (.80, 1, "OFF")):
        y = Y(top)
        out.append(rect(X(.22), y, 10, 34, "#eee", 1))
        out += [f'<circle cx="{X(.22) + 5}" cy="{y + 4 + i * 8.6}" r="1.7" fill="#a88b2e"/>' for i in range(4)]
        out.append(rect(X(.22) - 2, y + setting * 8.6 - 1, 14, 18.5, "#ffd800", 2, 'stroke="#7a6400"'))
        for i, s in enumerate(("5V", "OFF", "3.3")):
            on = i == setting
            out.append(text(X(.33), y + 10.5 + i * 8.8, s, 7.5 if on else 6, "#ffd800" if on else "#999", "start",
                            "bold" if on else "normal"))
    # 5V/3.3V header, regulators, capacitor.
    out.append(rect(X(.2), Y(.31), 40, 19, "#eee", 1))
    out += [f'<circle cx="{X(.2) + 5 + i * 10}" cy="{Y(.31) + 5 + j * 9.5}" r="1.7" fill="#a88b2e"/>' for i in range(4) for j in range(2)]
    out += [rect(X(.24), Y(f), 22, 17, "#333", 1, 'stroke="#555"') + rect(X(.42), Y(f) + 3, 7, 11, "#bbb") for f in (.45, .58)]
    out.append(f'<circle cx="{X(.65)}" cy="{Y(.49)}" r="9" fill="#cfcfcf" stroke="#888"/>')
    # Barrel socket, push switch, power light, USB socket.
    out += [rect(X(.54), Y(.05), 62, 34, "#0a0a0a", 3, 'stroke="#555"'), text(X(.75), Y(.05) + 20, "9V IN", 9, "#7CFC7C", weight="bold")]
    out += [rect(X(.68), Y(.27), 36, 30, "#9a9a9a", 2), rect(X(.75), Y(.31), 17, 14, "#fff", 2), text(X(.61), Y(.36), "on/off", 6, "#ccc")]
    if plugged:
        out.append(f'<circle cx="{X(.88)}" cy="{Y(.5)}" r="13" fill="#3f3" opacity=".3"/>')
    out.append(f'<circle cx="{X(.88)}" cy="{Y(.5)}" r="7" fill="{"#3cff3c" if plugged else "#1d5a2a"}" stroke="#9c9"/>')
    out += [rect(X(.54), Y(.64), 60, 48, "#b9b9bb", 2, 'stroke="#777"'),
            text(X(.765), Y(.64) + 20, "USB", 9, "#900", weight="bold"), text(X(.765), Y(.64) + 31, "output only", 7.5, "#900", weight="bold")]
    if plugged:
        out.append(rect(X(1) - 3, Y(.05) + 4, 26, 26, "#222", 3)
                   + f'<path d="M{X(1) + 23},{Y(.05) + 17} h45" stroke="#222" stroke-width="6" fill="none"/>'
                   + text(X(1) + 32, Y(.05) - 1, "9V adaptor", 8))
    return "".join(out)


def led(long, short, colour, lit):
    (x1, y), (x2, _) = at(long), at(short)
    c = (x1 + x2) / 2
    glow = f'<circle cx="{c}" cy="{y - 26}" r="19" fill="{colour}" opacity=".35"/>' if lit else ""
    legs = "".join(f'<path d="M{x},{y} V{y - 9} L{c + s * 3},{y - 15}" stroke="#777" stroke-width="1.8" fill="none"/>' for x, s in ((x1, -1), (x2, 1)))
    return (glow + legs + f'<path d="M{c - 8},{y - 14} v-12 a8,8 0 0 1 16,0 v12 z" fill="{colour}" opacity="{1 if lit else .55}" stroke="#555" stroke-width=".7"/>'
            + rect(c - 9, y - 16, 18, 3.5, colour, 1, 'stroke="#555" stroke-width=".7"')
            + text(x1, y + 9.5, "long", 6.5, RED, weight="bold") + text(x2, y + 9.5, "short", 6.5, weight="bold"))


def resistor(a, b):
    import math
    (x1, y1), (x2, y2) = at(a), at(b)
    ang, cx, cy = math.degrees(math.atan2(y2 - y1, x2 - x1)), (x1 + x2) / 2, (y1 + y2) / 2
    bands = "".join(rect(-11 + i * 4.6 + (2 if i == 4 else 0), -4, 2.2, 8, c) for i, c in enumerate(("#d11", "#d11", "#000", "#000", "#7a3b10")))
    return (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#888" stroke-width="1.8"/><g transform="translate({cx},{cy}) rotate({ang:.1f})">'
            + rect(-14, -4, 28, 8, "#7fb6d6", 3, 'stroke="#456"') + bands + "</g>")


def button(cols):
    left, right = cols
    (x1, y1), (x2, y2) = at(f"e{left}"), at(f"f{right}")
    legs = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#ccc" stroke="#555"/>' for x in (x1, x2) for y in (y1, y2))
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    return legs + rect(cx - 13, cy - 11, 26, 22, "#3a3a3c", 2, 'stroke="#111"') + f'<circle cx="{cx}" cy="{cy}" r="7" fill="#e8c400" stroke="#765"/>'


def wire(points, colour, dashed=False):
    pts = [at(p) if isinstance(p, str) else p for p in points]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    if dashed:
        return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2.5" stroke-dasharray="5 4" opacity=".45"/>'
    ends = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{colour}"/>' for x, y in (pts[0], pts[-1]))
    return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5.5" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>' + ends)


def badge(x, y, n):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#0b57d0" stroke="#fff" stroke-width="1.5"/>' + text(x, y + 3.2, n, 9, "#fff", weight="bold")


# ---- the steps ------------------------------------------------------------------
# joins: what each part connects, end to end. The tests follow these.

BATT_JUMPER = {"kind": "wire", "joins": ("top+28", "a28"), "colour": RED, "badge": (-9, -1)}
BATT_LED = {"kind": "led", "joins": ("e28", "e26"), "colour": "#35c435", "badge": (-22, -20)}
BATT_RES = {"kind": "resistor", "joins": ("a26", "top-20"), "badge": (29, 5)}
DEAD_JUMPER = {"kind": "wire", "joins": ("a28", "bot+34"), "colour": RED, "badge": (-44, 112),
               "via": [(at("a34")[0], at("a28")[1])]}
_lane = lambda pin, side, y, to: [(side, at(pin)[1]), (side, y), (at(to)[0], y)]
GND_WIRE = {"kind": "wire", "joins": ("mega:GND", "top-58"), "colour": BLACK, "badge": (-60, 39),
            "via": [(at("mega:GND")[0], 270), (at("top-58")[0], 270)]}
D32_WIRE = {"kind": "wire", "joins": ("mega:32", "a52"), "colour": YELLOW, "badge": (-60, 159.5),
            "via": _lane("mega:32", 460, 285, "a52")}
BUTTON = {"kind": "button", "joins": ("e52", "f50"), "cols": (52, 50)}
BUTTON_EARTH = {"kind": "wire", "joins": ("j50", "bot-50"), "colour": BLACK, "badge": (10, 12)}
D6_WIRE = {"kind": "wire", "joins": ("mega:6", "a42"), "colour": ORANGE, "badge": (60, -24),
           "via": [(at("mega:6")[0], 45), (485, 45), (485, 300), (at("a42")[0], 300)]}
AUX_LED = {"kind": "led", "joins": ("e42", "e40"), "colour": "#e33", "badge": (-22, -20)}
AUX_RES = {"kind": "resistor", "joins": ("a40", "top-34"), "badge": (29, 5)}

LAMP = [BATT_JUMPER, BATT_LED, BATT_RES]
AUX = [GND_WIRE, D32_WIRE, BUTTON, BUTTON_EARTH, D6_WIRE, AUX_LED, AUX_RES]
LAMP_NOTES = ["Red jumper: BATT + rail to a28", "LED: long leg e28, short leg e26", "220 ohm resistor: a26 to the EARTH − rail"]

STEPS = {
    9: {"title": "Step 9: the power module on the breadboard", "parts": [], "power": False, "lit": [],
        "notes": ["Top jumper on 5V: that's the BATT rail.   Bottom jumper on OFF: that's the IGN rail.",
                  "+ lines up with red and − with blue, on both sides. Nothing plugged in yet."]},
    10: {"title": "Step 10: the battery lamp", "parts": LAMP, "power": False, "lit": [], "numbered": LAMP_NOTES},
    11: {"title": "Step 11: battery on", "parts": LAMP, "power": True, "lit": [BATT_LED],
         "notes": ["Adaptor in the round socket, module button pressed.", "The module's green light and your LED are both on."]},
    12: {"title": "Step 12: the ignition rail is dead", "parts": [DEAD_JUMPER, BATT_LED, BATT_RES], "power": True, "lit": [],
         "numbered": ["Only this end moves: from the BATT + rail to the IGN + rail"],
         "notes": ["The LED stays dark: nothing feeds the IGN rail yet."]},
    15: {"title": "Step 15: the button and the AUX2 lamp", "parts": LAMP + AUX, "power": False, "lit": [], "mega": True, "from": 1,
         "numbered": ["Mega GND to the EARTH − rail", "Mega D32 to a52, the button's top-left leg",
                      "j50 to the bottom EARTH − rail (the opposite leg)", "Mega D6 to a42",
                      "AUX2 LED: long leg e42, short leg e40", "220 ohm resistor: a40 to the EARTH − rail"],
         "notes": ["Nothing powered while you wire it. Nothing goes to the Mega's 5V.",
                   "With the breakout fitted, use the screw terminal with the same label: GND, D32, D6."]},
    22: {"title": "Step 22: pull the shared earth", "parts": LAMP + AUX, "power": True, "lit": [BATT_LED], "mega": True,
         "pulled": GND_WIRE,
         "notes": ["The wire from Mega GND to the EARTH rail is out.",
                   "Battery lamp: still lit.   Button and AUX2 lamp: both dead."]},
}


def draw(number):
    s = STEPS[number]
    whole = s.get("mega", False)
    fresh = [p for p in s["parts"] if p not in LAMP] if whole else s["parts"]
    fresh = [p for p in fresh if p is not BUTTON] if number != 12 else [DEAD_JUMPER]
    body = []
    if whole:
        with open(os.path.join(HERE, "art", "arduino-mega.svg"), encoding="utf-8") as f:
            art = f.read()
        # Keep the licence comment at the top of the file: the picture contains Wokwi's work.
        body.append(re.sub(r"<svg ", f'<svg x="{MX}" y="{MY}" ', art, count=1))
    body += [breadboard(), module(s["power"])]
    order = {"button": 0, "led": 1, "resistor": 2, "wire": 3}
    for part in sorted(s["parts"], key=lambda p: order[p["kind"]]):
        a, b = part["joins"]
        if part["kind"] == "wire":
            body.append(wire([a, *part.get("via", []), b], part["colour"], dashed=part is s.get("pulled")))
        elif part["kind"] == "led":
            body.append(led(a, b, part["colour"], part in s["lit"]))
        elif part["kind"] == "resistor":
            body.append(resistor(a, b))
        else:
            body.append(button(part["cols"]))
    if s.get("pulled"):
        x, y = at("top-58")[0], 300
        body.append(f'<path d="M{x - 9},{y - 9} l18,18 m0,-18 l-18,18" stroke="{RED}" stroke-width="4" stroke-linecap="round"/>'
                    + text(x + 14, y + 3, "pulled", 9, RED, "start", "bold"))
    elif s.get("numbered"):
        for n, part in enumerate(fresh, 1):
            x, y = at(part["joins"][0])
            dx, dy = part["badge"]
            body.append(badge(x + dx, y + dy, n))
    # What each rail is.
    lx = at("a15")[0] - 24 if not whole else at("a16")[0] - 8
    body += [tag(lx, BY - 9, "BATT + 5V", RED), tag(lx - 78, BY - 9, "EARTH −", "#2563c9"),
             tag(lx, BY + BH + 13, "IGN + dead", "#777"), tag(lx - 78, BY + BH + 13, "EARTH −", "#2563c9")]
    if whole:
        body += [tag(at("mega:32")[0] - 22, at("mega:32")[1] + 2, "D32", YELLOW, "#000"),
                 tag(at("mega:6")[0], at("mega:6")[1] + 17, "D6", ORANGE, "#000"),
                 tag(at("mega:GND")[0] - 22, at("mega:GND")[1] + 2, "GND", BLACK)]

    x0, w = (10, 730) if whole else (300, 440)
    y0 = 4 if whole else BY - 58
    body.append(text(x0 + 12, y0 + 20, s["title"], 14, anchor="start", weight="bold"))
    y = BY + BH + 38
    for n, line in enumerate(s.get("numbered", []), 1):
        body += [badge(x0 + 20, y - 3, n), text(x0 + 34, y, line, 10.5, anchor="start")]
        y += 18
    for line in s.get("notes", []):
        body.append(text(x0 + 12, y, line, 9 if not whole else 10.5, anchor="start"))
        y += 16
    h = y - y0
    alt = ". ".join([s["title"], *s.get("numbered", []), *s.get("notes", [])])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{x0} {y0} {w} {h}" '
            f'width="{w * 1.6:.0f}" height="{h * 1.6:.0f}" font-family="Helvetica, Arial, sans-serif" role="img">'
            f"<title>{alt}</title>" + rect(x0, y0, w, h, "#fff") + "".join(body) + "</svg>\n")


if __name__ == "__main__":
    for step in STEPS:
        path = os.path.join(OUT, f"day02-step{step:02d}.svg")
        with open(path, "w") as f:
            f.write(draw(step))
        print("drew", os.path.relpath(path))
