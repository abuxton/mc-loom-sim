#!/usr/bin/env python3
"""Draw a day's breadboard, hole for hole, one picture per wiring step.

    python3 tools/breadboard.py      # writes docs/wiring/dayNN-stepNN.svg

The Mega is Wokwi's artwork (tools/art/). The breadboard and the MB102 power
module are drawn to match the photo in ELEGOO's datasheet: column 63 on the
left, the module on columns 1-13 at the right, + above - on both rail pairs.
The relay board follows the photo on ELEGOO's wiki. Standard library only.

Holes: "a28".."j28" for the columns; "top+28", "top-28", "bot+28", "bot-28" for
the rail hole in line with column 28. Mega pins: "mega:32". Relay board:
"relay:IN1", "relay:COM1" and so on. Key switch: "key:1", "key:2". The handlebars'
own half-size board, from Day 4: "bar:a29", "bar:bot-27".
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "wiring")
P = 9.6                                   # hole spacing in px: 0.1 inch, as Wokwi
BX, BY = 30, 340                          # breadboard's top-left corner
BW, BH = 28 + 62 * P, 188
MX, MY = 60, 60                           # Mega's top-left corner
MEGA = {"32": (361, 65.5), "6": (200, 9), "GND": (361, 171.25),
        "5V": (361, 7.9), "22": (361, 17.5), "40": (361, 103.9)}
RX, RY, RW, RH = 30, 600, 506, 197        # relay board: 134 x 52 mm, below the breadboard
HX, HY = 560, 112                         # handlebar board's top-left corner: 30 columns
HW = 28 + 29 * P
KX, KY = -98, 398                         # middle of the key switch
RELAY = {"NC1": (25, 27), "COM1": (44.5, 27), "NO1": (64, 27), "GND": (450, 181), "VCC2": (460.5, 181), "JD-VCC": (471, 181)}
RELAY.update({n: (207.5 + i * 9.7, 181) for i, n in enumerate(["GND2", *(f"IN{i}" for i in range(1, 9)), "VCC"])})
ROWS = {"top+": 12, "top-": 21.6, "bot+": 165.6, "bot-": 175.2}
ROWS.update({r: 45.6 + i * P for i, r in enumerate("abcde")})
ROWS.update({r: 103.2 + i * P for i, r in enumerate("fghij")})
RED, BLACK, YELLOW, ORANGE, WHITE = "#d22", "#222", "#e0b000", "#ee7a10", "#fdfdfd"


def split(hole, columns=63):
    m = re.fullmatch(r"(top[+-]|bot[+-]|[a-j])(\d+)", hole)
    row, col = m[1], int(m[2])
    if not 1 <= col <= columns or (len(row) > 1 and not (2 <= col <= columns - columns % 30 and (col - 2) % 6 < 5)):
        raise ValueError(f"no such hole: {hole}")
    return row, col


def at(place):
    if place.startswith("mega:"):
        x, y = MEGA[place[5:]]
        return MX + x, MY + y
    if place.startswith("relay:"):
        x, y = RELAY[place[6:]]
        return RX + x, RY + y
    if place.startswith("key:"):
        return KX + 30, KY + (-9.6 if place == "key:1" else 9.6)
    if place.startswith("bar:"):
        row, col = split(place[4:], 30)
        return HX + 14 + (30 - col) * P, HY + ROWS[row]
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
    edge = 'stroke="#555" stroke-width=".8"' if fill == WHITE else ""
    return rect(x - w / 2, y - size * 0.95, w, size * 1.5, fill, 3, edge) + text(x, y + size * 0.15, s, size, colour, weight="bold")


def breadboard(BX=BX, BY=BY, BW=BW, columns=63, first=15, prefix=""):
    out = [rect(BX, BY, BW, BH, "#f6f6f2", 5, 'stroke="#c9c9c2"'), rect(BX + 4, BY + 90, BW - 8, 7, "#e0e0d9")]
    for row, dy, c in (("top+", -6, RED), ("top-", 6, "#2563c9"), ("bot+", -6, RED), ("bot-", 6, "#2563c9")):
        y = BY + ROWS[row] + dy
        out.append(f'<line x1="{BX + 12}" x2="{BX + BW - 8}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="1.2"/>')
        out.append(text(BX + 6, BY + ROWS[row] + 3, row[-1].replace("-", "−"), 9, c, weight="bold"))
    for row in ROWS:
        for col in range(1, columns + 1):
            try:
                x, y = at(f"{prefix}{row}{col}")
            except ValueError:
                continue
            out.append(rect(x - 2, y - 2, 4, 4, "#444", 0.8))
        if len(row) == 1:
            out.append(text(BX + 5, BY + ROWS[row] + 2, row, 6, "#666"))
    for col in range(first, columns + 1, 5):
        x = at(f"{prefix}a{col}")[0]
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


def resistor(a, b, colours):
    import math
    (x1, y1), (x2, y2) = at(a), at(b)
    ang, cx, cy = math.degrees(math.atan2(y2 - y1, x2 - x1)), (x1 + x2) / 2, (y1 + y2) / 2
    bands = "".join(rect(-11 + i * 4.6 + (2 if i == 4 else 0), -4, 2.2, 8, c) for i, c in enumerate(colours))
    return (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#888" stroke-width="1.8"/><g transform="translate({cx},{cy}) rotate({ang:.1f})">'
            + rect(-14, -4, 28, 8, "#7fb6d6", 3, 'stroke="#456"') + bands + "</g>")


def button(joins, cap="#e8c400"):
    (x1, y1), (x2, y2) = at(joins[0]), at(joins[1])
    legs = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#ccc" stroke="#555"/>' for x in (x1, x2) for y in (y1, y2))
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    return legs + rect(cx - 13, cy - 11, 26, 22, "#3a3a3c", 2, 'stroke="#111"') + f'<circle cx="{cx}" cy="{cy}" r="{7 if cap == "#e8c400" else 9}" fill="{cap}" stroke="#765"/>'


def relay_board(on, powered):
    """ELEGOO's 8-channel board: screw terminals along the top, header pins along the bottom."""
    out = [rect(RX, RY, RW, RH, "#0b5f8f", 5, 'stroke="#083f60"')]
    out += [f'<circle cx="{RX + x}" cy="{RY + y}" r="6" fill="#fff" stroke="#7aa"/>' for x in (10, RW - 10) for y in (10, RH - 10)]
    for k in range(8):
        x = RX + 17 + k * 60.2
        live = on and k == 0
        first = k == 0
        out.append(rect(x - 2, RY + 14, 58, 27, "#3d7fd0", 2, 'stroke="#235a9c"'))
        for i, name in enumerate(("NC", "COM", "NO")):
            sx = x + 8 + i * 19.5
            out.append(f'<circle cx="{sx:.1f}" cy="{RY + 27}" r="6" fill="#cfc48a" stroke="#665"/>')
            if first:
                out.append(text(sx, RY + 50, name, 7.5, "#fff", weight="bold"))
        # The switch symbol printed on the board: the arm rests on NC until the coil pulls it over.
        tip = x + 34 if live else x + 21
        out.append(f'<path d="M{x + 8},{RY + 14} v-7 h12 M{x + 47},{RY + 14} v-7 h-12 M{x + 27.5},{RY + 14} L{tip},{RY + 7}" '
                   f'fill="none" stroke="{"#ffe34d" if live else "#fff"}" stroke-width="1.3"/>')
        out.append(rect(x, RY + 56, 54, 66, "#2f86e0", 2, 'stroke="#1b5fa8"'))
        out.append(text(x + 27, RY + 86, f"K{k + 1}", 13, "#fff", weight="bold"))
        if first:
            out.append(text(x + 27, RY + 102, "IGN", 10, "#ffe34d", weight="bold"))
            if live and powered:
                out.append(text(x + 27, RY + 115, "click!", 8, "#fff"))
        out.append(rect(x + 30, RY + 130, 15, 22, "#1a1a1a", 1))
        if live:
            out.append(f'<circle cx="{x + 14}" cy="{RY + 148}" r="9" fill="#f44" opacity=".45"/>')
        out.append(rect(x + 9, RY + 145, 10, 6, "#ff4a3d" if live else "#e8e8e8", 1))
    for names in (["GND2", *(f"IN{i}" for i in range(1, 9)), "VCC"], ["GND", "VCC2", "JD-VCC"]):
        xs = [RELAY[n][0] for n in names]
        out.append(rect(RX + xs[0] - 5, RY + 176, xs[-1] - xs[0] + 10, 10, "#111", 1))
        out += [f'<circle cx="{RX + x}" cy="{RY + 181}" r="1.8" fill="#d8c98a"/>' for x in xs]
    for n, dx in (("GND2", -10), ("VCC", 11)):
        out.append(text(RX + RELAY[n][0] + dx, RY + 173, n[:3], 6.5, "#fff", weight="bold"))
    out.append(text(RX + RELAY["IN1"][0], RY + 173, "IN1", 6.5, "#ffe34d", weight="bold"))
    out.append(text(RX + RELAY["GND"][0] - 9, RY + 173, "GND", 6.5, "#fff", weight="bold"))
    out.append(text(RX + RELAY["VCC2"][0], RY + 166, "VCC", 6.5, "#9cc", weight="bold"))
    out.append(text(RX + RELAY["JD-VCC"][0] + 7, RY + 173, "JD-VCC", 6.5, "#ffe34d", "middle", "bold"))
    return "".join(out)


def key_switch(on):
    slot = 0 if on else 90
    return (f'<circle cx="{KX}" cy="{KY}" r="31" fill="#b9bcc2" stroke="#777"/><circle cx="{KX}" cy="{KY}" r="23" fill="#dfe1e5" stroke="#888"/>'
            + f'<g transform="rotate({slot} {KX} {KY})">' + rect(KX - 13, KY - 2.5, 26, 5, "#333", 2) + "</g>"
            + text(KX, KY - 38, "Key switch", 10, weight="bold")
            + text(KX, KY + 46, "ON" if on else "OFF", 11, "#15803d" if on else "#777", weight="bold"))


def wire(points, colour, dashed=False):
    pts = [at(p) if isinstance(p, str) else p for p in points]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    if dashed:
        return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2.5" stroke-dasharray="5 4" opacity=".45"/>'
    # A white wire needs a dark edge to show up on a white board.
    halo, edge = ("#555", ' stroke="#555" stroke-width=".8"') if colour == WHITE else ("#fff", "")
    ends = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{colour}"{edge}/>' for x, y in (pts[0], pts[-1]))
    return (f'<path d="{d}" fill="none" stroke="{halo}" stroke-width="{4.8 if edge else 5.5}" stroke-linejoin="round"/>'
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
BUTTON = {"kind": "button", "joins": ("e52", "f50"), "cap": "#1f9d4d"}     # the cap shows from Day 4
BUTTON_EARTH = {"kind": "wire", "joins": ("j50", "bot-50"), "colour": BLACK, "badge": (10, 12)}
D6_WIRE = {"kind": "wire", "joins": ("mega:6", "a42"), "colour": ORANGE, "badge": (60, -24),
           "via": [(at("mega:6")[0], 45), (485, 45), (485, 300), (at("a42")[0], 300)]}
AUX_LED = {"kind": "led", "joins": ("e42", "e40"), "colour": "#e33", "badge": (-22, -20)}
AUX_RES = {"kind": "resistor", "joins": ("a40", "top-34"), "badge": (29, 5)}

LAMP = [BATT_JUMPER, BATT_LED, BATT_RES]
AUX = [GND_WIRE, D32_WIRE, BUTTON, BUTTON_EARTH, D6_WIRE, AUX_LED, AUX_RES]
LAMP_NOTES = ["Red jumper: BATT + rail to a28", "LED: long leg e28, short leg e26", "220 ohm resistor: a26 to the EARTH − rail"]

DAY2 = {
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


# Day 3: the relay board and the key. Day 2's three Mega wires get new lanes to make room.
_right = lambda pin, side, lane, to: [(side, at(pin)[1]), (side, lane), (at(to)[0], lane)]
GND3 = dict(GND_WIRE, via=[(at("mega:GND")[0], 289), (at("top-58")[0], 289)])
D32_3 = dict(D32_WIRE, via=_right("mega:32", 466, 300, "a52"))
D6_3 = dict(D6_WIRE, via=[(at("mega:6")[0], 45), (510, 45), (510, 311), (at("a42")[0], 311)])
DAY2_LEFT_IN = [*LAMP, GND3, D32_3, BUTTON, BUTTON_EARTH, D6_3, AUX_LED, AUX_RES]

_under = lambda y: RY + RH + y
COIL_FEED = {"kind": "wire", "joins": ("top+59", "relay:JD-VCC"), "colour": RED, "badge_at": (6, 480),
             "via": [(at("top+59")[0], 322), (6, 322), (6, _under(34)), (at("relay:JD-VCC")[0], _under(34))]}
COIL_EARTH = {"kind": "wire", "joins": ("bot-14", "relay:GND"), "colour": BLACK, "badge_at": (560, 690),
              "via": [(at("bot-14")[0], 566), (560, 566), (560, _under(12)), (at("relay:GND")[0], _under(12))]}
FIVE_IN = {"kind": "wire", "joins": ("mega:5V", "a63"), "colour": "#d1478c", "badge_at": (300, 267),
           "via": _right("mega:5V", 488, 267, "a63")}
FIVE_VCC = {"kind": "wire", "joins": ("b63", "relay:VCC"), "colour": "#d1478c", "badge_at": (-7, 530),
            "via": [(-7, at("b63")[1]), (-7, _under(23)), (at("relay:VCC")[0], _under(23))]}
D40_WIRE = {"kind": "wire", "joins": ("mega:40", "relay:IN1"), "colour": "#7c3aed", "badge_at": (240, 256),
            "via": [(455, at("mega:40")[1]), (455, 256), (-20, 256), (-20, _under(12)), (at("relay:IN1")[0], _under(12))]}
IGN_FEED = {"kind": "wire", "joins": ("top+60", "relay:COM1"), "colour": RED, "badge_at": (19, 500),
            "via": [(at("top+60")[0], 333), (19, 333), (19, 572), (at("relay:COM1")[0], 572)]}
IGN_OUT = {"kind": "wire", "joins": ("relay:NO1", "bot+58"), "colour": ORANGE, "badge_at": (107, 572),
           "via": [(at("relay:NO1")[0], 560), (at("bot+58")[0], 560)]}
IGN_JUMPER = {"kind": "wire", "joins": ("bot+34", "j34"), "colour": ORANGE, "badge_at": (at("j34")[0] - 11, 489)}
IGN_LED = {"kind": "led", "joins": ("h34", "h32"), "colour": "#3b82f6", "badge_at": (at("h34")[0] - 14, at("h34")[1] - 22)}
IGN_RES = {"kind": "resistor", "joins": ("j32", "bot-26"), "badge_at": (at("j32")[0] + 42, 489)}
LOCK_WIRE = {"kind": "wire", "joins": ("mega:22", "a61"), "colour": "#0891b2", "badge_at": (360, 278),
             "via": _right("mega:22", 477, 278, "a61")}
KEY_LIVE = {"kind": "wire", "joins": ("key:1", "c63"), "colour": RED, "badge_at": (-42, KY - 9.6),
            "via": [(-32, KY - 9.6), (-32, at("c63")[1])]}
KEY_LOCK = {"kind": "wire", "joins": ("key:2", "e61"), "colour": BLACK, "badge_at": (-42, KY + 11),
            "via": [(-32, KY + 9.6), (-32, at("e61")[1])]}
PULL_DOWN = {"kind": "resistor", "joins": ("d61", "d57"), "bands": ("#7a3b10", "#000", "#000", "#d11", "#7a3b10"),
             "badge_at": (at("d59")[0], at("d59")[1] + 13)}
PULL_EARTH = {"kind": "wire", "joins": ("a57", "top-57"), "colour": BLACK, "badge_at": (at("a57")[0] + 11, at("a57")[1] - 10)}

COILS = [COIL_FEED, COIL_EARTH]
SIGNALS = [FIVE_IN, FIVE_VCC, D40_WIRE]
FEED = [IGN_FEED, IGN_OUT, IGN_JUMPER, IGN_LED, IGN_RES]
KEY = [LOCK_WIRE, KEY_LIVE, KEY_LOCK, PULL_DOWN, PULL_EARTH]
_day3 = {"mega": True, "relay": True, "view": (-150, 880), "text_y": RY + RH + 62}

DAY3 = {
    10: {**_day3, "title": "Step 10: the relay board's coil side", "parts": DAY2_LEFT_IN + COILS, "fresh": COILS,
         "numbered": ["BATT + rail to JD-VCC (the pin at the very end)", "Bottom EARTH − rail to GND, two pins along"],
         "notes": ["The little blue jumper is off, and the VCC pin between them stays empty.",
                   "Faded wires are already fitted. Nothing powered while you wire it."]},
    11: {**_day3, "title": "Step 11: the relay board's signal side", "parts": DAY2_LEFT_IN + COILS + SIGNALS, "fresh": SIGNALS,
         "numbered": ["Mega 5V to a63", "b63 to VCC, at the end of the long row of pins", "Mega D40 to IN1"],
         "notes": ["Column 63 is the Mega's own 5V. It never touches the BATT rail."]},
    18: {**_day3, "title": "Step 18: the ignition feed", "parts": DAY2_LEFT_IN + COILS + SIGNALS + FEED, "fresh": FEED,
         "numbered": ["BATT + rail to K1's middle screw, COM", "K1's right-hand screw, NO, to the IGN + rail",
                      "IGN + rail to j34", "Ignition LED: long leg h34, short leg h32", "220 ohm resistor: j32 to the bottom EARTH − rail"],
         "notes": ["The power module's bottom jumper stays on OFF. Only the relay feeds that rail."]},
    21: {**_day3, "title": "Step 21: the key", "parts": DAY2_LEFT_IN + COILS + SIGNALS + FEED + KEY, "fresh": KEY, "key": True,
         "numbered": ["Mega D22 to a61", "One key wire to c63, the Mega's 5V", "The other key wire to e61",
                      "10k resistor (brown, black, black, red, brown): d61 to d57", "a57 to the top EARTH − rail"],
         "notes": ["Either key wire can go to either place: it's only a switch."]},
    26: {**_day3, "title": "Step 26: key on", "parts": DAY2_LEFT_IN + COILS + SIGNALS + FEED + KEY, "key": True, "power": True,
         "relay_on": True, "key_on": True, "lit": [BATT_LED, IGN_LED],
         "notes": ["Key on: D22 goes HIGH, the Mega pulls IN1 LOW, relay 1 clicks and the IGN rail comes alive.",
                   "The battery lamp's lit either way. The AUX2 button has a rest until Day 4."]},
    28: {**_day3, "title": "Step 28: the ignition feed pulled out", "parts": DAY2_LEFT_IN + COILS + SIGNALS + FEED + KEY, "key": True,
         "power": True, "relay_on": True, "key_on": True, "lit": [BATT_LED], "pulled": IGN_FEED, "pulled_at": (19, 552),
         "notes": ["The relay still clicks and its red light's still on. The IGN rail is dead."]},
}

# Day 4: five handlebar buttons on a board of their own, beside the Mega. Six columns apart,
# so 6 mm and 12 mm buttons both fit. The buttons' real legs may sit in rows d and g.
# Colours are the owner's own: each button's earth and signal wires match. Red is kept for power.
BARS = [("LEFT", 23, 29, YELLOW), ("RIGHT", 24, 23, WHITE), ("LIGHT", 25, 17, "#159a6c"),
        ("START", 26, 11, "#777"), ("HORN", 27, 5, ORANGE)]
BAR_CAPS = ["#f2c500", "#2467c9", "#222", "#1f9d4d", "#d22"]       # yellow, blue, black, green, red
BAR_COLOURS = {YELLOW: "yellow", WHITE: "white", "#159a6c": "green", "#777": "grey", ORANGE: "orange"}
BAR_EARTH = {"kind": "wire", "joins": ("top-16", "bar:bot-30"), "colour": BLACK, "badge_at": (HX - 12, HY + BH + 26),
             "via": [(at("top-16")[0], 324), (at("bar:bot-30")[0], 324)]}
BAR_BUTTONS = [{"kind": "button", "cap": cap, "joins": (f"bar:e{c}", f"bar:f{c - 2}"), "badge_at": (at(f"bar:e{c}")[0] + 9.6, at("bar:a1")[1] + 12)}
               for (_, _, c, _), cap in zip(BARS, BAR_CAPS)]
BAR_EARTHS = [{"kind": "wire", "joins": (f"bar:j{c - 2}", f"bar:bot-{c - 2}"), "colour": colour} for _, _, c, colour in BARS]


def _signal(k, to=None):
    _, pin, col, colour = BARS[k]
    to = to or f"bar:a{col}"
    return {"kind": "wire", "joins": (f"mega:{pin}", to), "colour": colour, "badge_at": (at(to)[0] - 11, at("bar:a1")[1]),
            "via": [(at(to)[0], 38 - k * 7)]}      # on_breakout() does the Mega's end


BAR_SIGNALS = [_signal(k) for k in range(5)]
CHAFED = _signal(0, "bar:bot-28")
ALL_DAY3 = DAY2_LEFT_IN + COILS + SIGNALS + FEED + KEY
_wired = ALL_DAY3 + [BAR_EARTH] + BAR_BUTTONS + BAR_EARTHS
_day4 = {**_day3, "key": True, "bars": True, "terminals": True, "view": (-150, 1040), "top": -24}
_running = {**_day4, "power": True, "relay_on": True, "key_on": True}

# The GeeekPi terminal breakout, from the owner's photo turned to match the bench pictures: USB on
# the left. Each block from top to bottom. Wires go in on a block's left, screws are on its right.
BREAKOUT = [b.split() for b in (
    "SCL SDA AREF IOREF RESET VIN A12 A8 A4 A0 GND 3V3", "13 12 11 10 9 8 A13 A9 A5 A1 GND 3V3",
    "7 6 5 4 3 2 A14 A10 A6 A2 GND 3V3", "14 15 16 17 0 1 A15 A11 A7 A3 GND 3V3",
    "18 19 20 21 22 23 24 25 26 27 GND 5V", "28 29 30 31 - - - - 32 33 GND 5V",
    "34 36 38 40 42 44 46 48 50 52 GND 5V", "35 37 39 41 43 45 47 49 51 53 GND 5V")]
MOVED = [(GND3, "the main board's EARTH − rail"), (FIVE_IN, "a63"), (LOCK_WIRE, "a61, the key"),
         (D32_3, "a52, the AUX2 button"), (D6_3, "a42, the AUX2 lamp"), (D40_WIRE, "IN1 on the relay board")]


def terminal(pin):
    """Block and place of the terminal to use. GND and 5V: the ones on the block with 22 to 27."""
    for b in (4, *range(8)):
        if pin in BREAKOUT[b]:
            return b, BREAKOUT[b].index(pin)
    raise ValueError(f"no such terminal: {pin}")


# The same breakout on the bench: where its blocks sit, how far left of its block each wire turns
# (so they don't cross more than they must), and how many of the wire's own bends to keep.
TX, TY, TW, TH, TPITCH, TCELL = 56, 46, 492, 204, 56, 14.5
TURNS = {"5V": (6, 1), "GND": (12, 1), "22": (27, 1), "32": (12, 1), "6": (12, 1), "40": (12, 3),
         **{str(pin): (5 + k * 4.4, 1) for k, (_, pin, _, _) in enumerate(BARS)}}


def terminal_at(pin):
    """The left edge of a terminal's block, level with the terminal: where its wire goes in."""
    b, i = terminal(pin)
    return TX + 36 + b * TPITCH, TY + 15 + (i + .5) * TCELL


def on_breakout(part):
    """A wire's path when its Mega end is in the breakout's terminal, not the Mega's own socket."""
    pin = part["joins"][0][5:]
    (x, y), (left, keep) = terminal_at(pin), TURNS[pin]
    rest = part["via"][-keep:]
    return [(x, y), (x - left, y), (x - left, rest[0][1]), *rest, part["joins"][1]]


def breakout_board(parts):
    """The breakout on top of the Mega, with only the Mega's sockets for USB and power showing."""
    used = {terminal(p["joins"][0][5:]): p["colour"] for p in parts if p["joins"][0].startswith("mega:")}
    later = {terminal(str(pin)) for _, pin, _, _ in BARS} - set(used)
    out = [rect(TX - 26, TY + 28, 40, 40, "#b9b9bb", 2, 'stroke="#777"'), rect(TX - 16, TY + 148, 30, 34, "#0a0a0a", 3),
           rect(TX, TY, TW, TH, "#1b1b1d", 6, 'stroke="#000"')]
    for x0, y0, across, down in ((TX + 20, TY + 4, 34, 1), (TX + 20, TY + TH - 10, 34, 1), (TX + TW - 25, TY + 12, 2, 18)):
        out += [rect(x0 + i * 9.6, y0 + j * 9.9, 6, 6, "#000", 1, 'stroke="#555" stroke-width=".8"') for i in range(across) for j in range(down)]
    for b, names in enumerate(BREAKOUT):
        for i, name in enumerate(names):
            if name == "-":
                continue
            x, y = TX + 36 + b * TPITCH, TY + 15 + i * TCELL
            colour = used.get((b, i))
            fill, ink = (colour, "#000" if colour in (YELLOW, WHITE) else "#fff") if colour else ("#fff", "#222")
            if not colour and name in ("GND", "3V3", "5V"):
                fill, ink = "#333" if name == "GND" else "#c0392b", "#fff"
            ring = 'stroke="#ffd800" stroke-width="1.4"' if (b, i) in later else ""
            out += [rect(x, y, 29, TCELL - .7, "#2b8fd0", 1), rect(x + 1, y + 1, 19, TCELL - 2.7, fill, 1, ring),
                    f'<circle cx="{x + 24.6:.1f}" cy="{y + 7:.1f}" r="3.2" fill="#cfc48a" stroke="#665" stroke-width=".7"/>',
                    text(x + 10.5, y + 9.6, name, 5.2 if len(name) > 3 else 7.4, ink, weight="bold")]
    return "".join(out)


def breakout_map(s):
    x0, top, pitch, cell = 40, 62, 88, 21
    used = {terminal(part["joins"][0][5:]): (n, part["colour"]) for n, (part, _) in enumerate(MOVED, 1)}
    later = {terminal(str(pin)) for _, pin, _, _ in BARS}
    out = [rect(x0 - 26, top - 14, 8 * pitch + 24, 12 * cell + 28, "#1b1b1d", 6), text(x0 - 12, 26, s["title"], 14, anchor="start", weight="bold"),
           text(x0 - 26, 43, "◀ USB end", 9.5, "#555", "start"), text(x0 + 8 * pitch - 2, 43, "double row of pins ▶", 9.5, "#555", "end")]
    for b, names in enumerate(BREAKOUT):
        for i, name in enumerate(names):
            x, y = x0 + b * pitch, top + i * cell
            if name == "-":
                continue
            n, colour = used.get((b, i), (0, None))
            out.append(rect(x, y, 60, cell - 1, "#2b8fd0", 1) + rect(x + 1, y + 6, 8, 8, "#0c2c42")
                       + f'<circle cx="{x + 53}" cy="{y + 10}" r="5" fill="#cfc48a" stroke="#665"/>')
            ring = 'stroke="#ffd800" stroke-width="2"' if (b, i) in later else ""
            out.append(rect(x + 11, y + 1, 35, cell - 3, colour or "#fff", 1, ring)
                       + text(x + 28.5, y + 13.5, name, 9.5, ("#000" if colour == YELLOW else "#fff") if colour else "#222", weight="bold"))
            if n:
                out.append(f'<path d="M{x - 12},{y + 10} h16" stroke="{colour if colour != BLACK else "#999"}" stroke-width="4"/>' + badge(x - 13, y + 10, n))
    y = top + 12 * cell + 36
    lines = [f"{part['joins'][0][5:]} terminal: the wire to {where}" for part, where in MOVED]
    for n, line in enumerate(lines, 1):
        out += [badge(x0 - 18, y - 3, n), text(x0 - 4, y, line, 10.5, anchor="start")]
        y += 18
    for line in s["notes"]:
        out.append(text(x0 - 26, y, line, 10.5, anchor="start"))
        y += 16
    w = 8 * pitch + 52
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {y}" width="{w * 1.6:.0f}" height="{y * 1.6:.0f}" '
            f'font-family="Helvetica, Arial, sans-serif" role="img"><title>{". ".join([s["title"], *lines, *s["notes"]])}</title>'
            + rect(0, 0, w, y, "#fff") + "".join(out) + "</svg>\n")


DAY4 = {
    6: {"title": "Step 6: the breakout's terminals", "parts": ALL_DAY3, "breakout": True,
        "notes": ["Wires go in on the left of each block, and the screws are on the right.",
                  "Yellow outlines: 23 to 27, for the handlebars at step 24. Leave them empty for now.",
                  "The red 3V3 terminals look a lot like the 5V ones. Nothing here uses 3V3."]},
    22: {**_day4, "title": "Step 22: the handlebar board", "parts": ALL_DAY3 + [BAR_EARTH], "fresh": [BAR_EARTH],
         "numbered": ["Main board's top EARTH − rail to the handlebar board's bottom − rail"],
         "notes": ["Turn the small board so row a is at the top and column 30 is on the left, same way round as the big one.",
                   "One wire is the whole handlebar's way home. Nothing goes to either + rail on this board."]},
    23: {**_day4, "title": "Step 23: the five buttons", "parts": _wired, "fresh": BAR_BUTTONS + BAR_EARTHS, "badged": BAR_BUTTONS,
         "numbered": [f"{name}: legs in columns {c} and {c - 2}, across the middle gap. Then {BAR_COLOURS[colour]}, j{c - 2} to the bottom − rail" for name, _, c, colour in BARS],
         "notes": ["Small buttons sit in rows e and f. Bigger ones may reach d and g: same columns, so it makes no difference."]},
    24: {**_day4, "title": "Step 24: the five signal wires", "parts": _wired + BAR_SIGNALS, "fresh": BAR_SIGNALS,
         "numbered": [f"Mega D{pin} to a{c}: {name}, {BAR_COLOURS[colour]}" for name, pin, c, colour in BARS],
         "notes": ["Each button's two wires are on opposite corners: one leg to the Mega, the far one to earth."]},
    26: {**_running, "title": "Step 26: every button works", "parts": _wired + BAR_SIGNALS, "lit": [BATT_LED, IGN_LED, AUX_LED],
         "notes": ["Key on, AUX2 pressed once: the red heated-grips lamp stays lit until you press it again.",
                   "The other five report to the console. They get their own jobs from Day 5."]},
    27: {**_running, "title": "Step 27: the handlebar earth pulled out", "parts": _wired + BAR_SIGNALS, "lit": [BATT_LED, IGN_LED, AUX_LED],
         "pulled": BAR_EARTH, "pulled_at": (at("bar:bot-30")[0], 325),
         "notes": ["Five dead buttons, one missing wire. AUX2 still works: it's on the other board, with its own earth."]},
    28: {**_running, "title": "Step 28: a chafed wire", "parts": _wired + [CHAFED] + BAR_SIGNALS[1:], "lit": [BATT_LED, IGN_LED, AUX_LED],
         "fresh": [CHAFED], "badged": [], "numbered": [],
         "notes": ["LEFT's wire has moved from a29 to the bottom − rail, as if it had rubbed through on the frame.",
                   "The Mega can't tell that from a finger that never lets go."]},
}
DAYS = {2: DAY2, 3: DAY3, 4: DAY4}
STEPS = DAY2


def draw(number, day=2):
    s = {"power": False, "lit": [], **DAYS[day][number]}
    if s.get("breakout"):
        return breakout_map(s)
    whole = s.get("mega", False)
    fresh = [p for p in s["parts"] if p not in LAMP] if whole else s["parts"]
    fresh = [p for p in fresh if p is not BUTTON] if s["parts"][:1] != [DEAD_JUMPER] else [DEAD_JUMPER]
    fresh = s.get("fresh", fresh)
    body = []
    terminals = s.get("terminals", False)
    if terminals:
        body.append(breakout_board(s["parts"]))
    elif whole:
        with open(os.path.join(HERE, "art", "arduino-mega.svg"), encoding="utf-8") as f:
            art = f.read()
        # Keep the licence comment at the top of the file: the picture contains Wokwi's work.
        body.append(re.sub(r"<svg ", f'<svg x="{MX}" y="{MY}" ', art, count=1))
    body += [breadboard(), module(s["power"])]
    if s.get("relay"):
        body.append(relay_board(s.get("relay_on", False), s["power"]))
    if s.get("bars"):
        body.append(breadboard(HX, HY, HW, 30, 5, "bar:"))
    if s.get("key"):
        body.append(key_switch(s.get("key_on", False)))
    order = {"button": 0, "led": 1, "resistor": 2, "wire": 3}
    for part in sorted(s["parts"], key=lambda p: order[p["kind"]]):
        a, b = part["joins"]
        start = len(body)
        if part["kind"] == "wire":
            points = on_breakout(part) if terminals and a.startswith("mega:") else [a, *part.get("via", []), b]
            body.append(wire(points, part["colour"], dashed=part is s.get("pulled")))
        elif part["kind"] == "led":
            body.append(led(a, b, part["colour"], part in s["lit"]))
        elif part["kind"] == "resistor":
            body.append(resistor(a, b, part.get("bands", ("#d11", "#d11", "#000", "#000", "#7a3b10"))))
        else:
            body.append(button(part["joins"], part["cap"]) if terminals else button(part["joins"]))
        if "fresh" in s and part not in s["fresh"]:
            body[start:] = ['<g opacity=".3">', *body[start:], "</g>"]
    if s.get("pulled"):
        x, y = s.get("pulled_at", (at("top-58")[0], 300))
        body.append(f'<path d="M{x - 9},{y - 9} l18,18 m0,-18 l-18,18" stroke="{RED}" stroke-width="4" stroke-linecap="round"/>'
                    + text(x + 14, y + 3, "pulled", 9, RED, "start", "bold"))
    elif s.get("numbered"):
        for n, part in enumerate(s.get("badged", fresh), 1):
            if "badge_at" in part:
                body.append(badge(*part["badge_at"], n))
            else:
                (x, y), (dx, dy) = at(part["joins"][0]), part["badge"]
                body.append(badge(x + dx, y + dy, n))
    # What each rail is.
    lx = at("a15")[0] - 24 if not whole else at("a18" if s.get("relay") else "a16")[0] - 8
    body += [tag(lx, BY - 9, "BATT + 5V", RED), tag(lx - 78, BY - 9, "EARTH −", "#2563c9"),
             tag(lx, BY + BH + 13, "IGN + live" if IGN_LED in s["lit"] else "IGN + dead",
                 "#15803d" if IGN_LED in s["lit"] else "#777"), tag(lx - 78, BY + BH + 13, "EARTH −", "#2563c9")]
    if whole and not terminals:              # the breakout has its own labels
        body += [tag(at("mega:32")[0] - 22, at("mega:32")[1] + 2, "D32", YELLOW, "#000"),
                 tag(at("mega:6")[0], at("mega:6")[1] + 17, "D6", ORANGE, "#000"),
                 tag(at("mega:GND")[0] - 22, at("mega:GND")[1] + 2, "GND", BLACK)]
    for pin, wired in (("5V", FIVE_IN), ("22", LOCK_WIRE), ("40", D40_WIRE)):
        if wired in s["parts"] and not terminals:
            x, y = at(f"mega:{pin}")
            body.append(tag(x - 22, y + (-3 if pin == "5V" else 5 if pin == "22" else 2), pin if pin == "5V" else f"D{pin}", wired["colour"]))

    if s.get("bars"):
        body.append(tag(at("bar:a3")[0], HY + BH + 26, "EARTH −", "#2563c9"))
        for (name, pin, col, colour), button_, signal in zip(BARS, BAR_BUTTONS, BAR_SIGNALS):
            if button_ in s["parts"]:
                body.append(tag(at(f"bar:a{col - 1}")[0], HY + BH + 10, name, "#444"))
            if signal in s["parts"] or CHAFED in s["parts"]:
                x = CHAFED["joins"][1] if signal not in s["parts"] else f"bar:a{col}"
                body.append(tag(at(x)[0], HY - 9, f"D{pin}", colour, "#000" if colour == WHITE else "#fff"))

    x0, w = s.get("view", (10, 730) if whole else (300, 440))
    y0 = s.get("top", 4) if whole else BY - 58
    body.append(text(x0 + 12, y0 + 20, s["title"], 14, anchor="start", weight="bold"))
    y = s.get("text_y", BY + BH + 38)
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
    for day, steps in DAYS.items():
        for step in steps:
            path = os.path.join(OUT, f"day{day:02d}-step{step:02d}.svg")
            with open(path, "w") as f:
                f.write(draw(step, day))
            print("drew", os.path.relpath(path))
