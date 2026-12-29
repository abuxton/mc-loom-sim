#!/usr/bin/env python3
"""Draw the parts in docs/parts.md, one picture each.

    python3 tools/parts.py      # writes docs/parts/*.svg

Parts that are in the wiring pictures come from tools/breadboard.py, so they look the
same in both. The rest are drawn here. They're for telling parts apart, not for measuring.
To add one: write it here, add it to PARTS, run `make wiring`, then list it in docs/parts.md.
Standard library only.
"""
import os
import re

import breadboard as bb
from breadboard import rect, text

OUT = os.path.join(bb.HERE, "..", "docs", "parts")
METAL, DARK, GOLD = "#c4c4c4", "#1b1b1d", "#d8c98a"


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'


def line(d, colour, width=3, extra=""):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def pins(x, y, n, step=10, down=True):
    return "".join(rect(x + i * step - 1.5, y, 3, 14 if down else -14, GOLD) for i in range(n))


# ---- already in the wiring pictures ---------------------------------------------

def mega():
    with open(os.path.join(bb.HERE, "art", "arduino-mega.svg"), encoding="utf-8") as f:
        return re.sub(r"<svg ", '<svg x="6" y="4" ', f.read(), count=1)      # Wokwi's, with its licence


def breakout():
    return bb.breakout_board([]).replace('stroke="#ffd800" stroke-width="1.4"', "")


def leds():
    colours = ("#d22", "#ffae00", "#35c435", "#3b82f6", "#f4f4f4")
    return "".join(bb.led(f"e{c}", f"e{c - 2}", colour, False).replace('opacity="0.55"', "")
                   for c, colour in zip(range(58, 28, -6), colours))


def resistor(*bands):
    return lambda: bb.resistor("c50", "c44", bands)


BROWN, BLK, REDB, GOLDB = "#7a3b10", "#000", "#d11", "#c9a227"


def buttons():
    return "".join(bb.button(b["joins"], b["cap"]) for b in bb.BAR_BUTTONS)


# ---- the rest -------------------------------------------------------------------

def adaptor():
    return (rect(14, 26, 58, 74, "#2a2a2c", 7) + "".join(rect(x, y, w, h, METAL, 1) for x, y, w, h in ((37, 8, 10, 18), (22, 100, 9, 14), (54, 100, 9, 14)))
            + text(43, 60, "9V 1A", 11, "#fff", weight="bold") + line("M72,78 C130,130 120,10 170,60 S196,96 206,60", "#2a2a2c", 4)
            + rect(200, 34, 12, 28, "#2a2a2c", 3) + rect(202, 20, 8, 15, METAL, 1))


def usb_cable():
    return (line("M52,40 C120,40 90,118 140,112 S170,40 188,62", "#3b7dd8", 6) + rect(26, 30, 30, 20, "#3b7dd8", 3) + rect(6, 33, 21, 14, METAL, 1)
            + rect(174, 58, 28, 26, "#3b7dd8", 3) + rect(179, 84, 18, 18, METAL, 2) + text(24, 22, "USB-A", 9) + text(188, 116, "USB-B", 9))


def wires(ends):
    def draw():
        out = []
        for i, colour in enumerate((bb.RED, bb.BLACK, bb.YELLOW, bb.WHITE, "#159a6c")):
            y, y2 = 18 + i * 21, 18 + i * 21
            edge = line(f"M44,{y} C90,{y - 14} 130,{y + 14} 176,{y2}", "#777", 5.4) if colour == bb.WHITE else ""
            out.append(edge + line(f"M44,{y} C90,{y - 14} 130,{y + 14} 176,{y2}", colour, 4))
            out += [rect(22, y - 5, 24, 10, DARK, 1), rect(174, y - 5, 24, 10, DARK, 1), rect(198, y - 1.3, 14, 2.6, METAL)]
            out.append(rect(8, y - 1.3, 14, 2.6, METAL) if ends == "mm" else rect(22, y - 2.5, 7, 5, "#777"))
        return "".join(out)
    return draw


def buzzer():
    return (pins(98, 88, 2, 24) + circle(110, 60, 42, DARK, 'stroke="#000"') + circle(110, 60, 34, "#fbfbfb") + circle(110, 60, 6, DARK)
            + text(110, 42, "REMOVE", 7, "#555") + text(110, 84, "SEAL", 7, "#555") + text(156, 30, "+", 18, "#222", weight="bold"))


def motor():
    blades = "".join(f'<ellipse cx="172" cy="38" rx="12" ry="24" fill="#d9d9d9" stroke="#aaa" transform="rotate({a} 172 62)"/>' for a in (0, 120, 240))
    return (line("M22,52 C4,60 4,96 30,104", bb.RED, 3) + line("M22,72 C10,80 18,104 44,108", bb.BLACK, 3) + rect(22, 36, 18, 52, "#f0a030", 3)
            + rect(40, 32, 70, 60, METAL, 8, 'stroke="#999"') + rect(110, 52, 10, 20, "#aaa", 2) + rect(120, 60, 24, 4, "#888") + blades + circle(172, 62, 9, "#f0a030"))


def diode():
    return rect(20, 50, 180, 4, METAL) + rect(80, 38, 60, 28, "#111", 3) + rect(124, 38, 8, 28, "#ddd") + text(98, 56, "1N4007", 8, "#ccc") + text(128, 84, "stripe", 9, "#555")


def lcd():
    dots = "".join(rect(41 + c * 9, 45 + r * 17, 7, 13, "#3c63d6", 1) for c in range(16) for r in range(2))
    return (rect(12, 12, 204, 92, "#1c7a4a", 3) + "".join(circle(x, y, 4, "#fff") for x in (20, 208) for y in (20, 96)) + rect(28, 28, 172, 62, "#111", 3)
            + rect(36, 38, 156, 42, "#1f3fae", 2) + dots + "".join(circle(44 + i * 9.4, 19, 2.2, GOLD) for i in range(16)))


def pot():
    return (pins(92, 100, 3, 18) + circle(110, 72, 36, "#2a2a2c", 'stroke="#000"') + rect(74, 78, 72, 24, "#2a2a2c", 3) + circle(110, 70, 17, "#555", 'stroke="#222"')
            + rect(107, 54, 6, 32, "#ddd", 1) + text(110, 98, "B10K", 9, "#ddd"))


def relay():
    return bb.relay_board(False, False)


def pn532():
    coil = "".join(rect(66 + i * 5, 18 + i * 5, 128 - i * 10, 86 - i * 10, "none", 6, 'stroke="#f2d28a" stroke-width="1.6"') for i in range(4))
    return (rect(12, 10, 196, 102, "#c0262d", 4) + coil + rect(110, 46, 38, 30, DARK, 2) + text(129, 64, "PN532", 8, "#ddd") + rect(22, 38, 30, 20, "#eee", 2)
            + "".join(rect(26, 41 + i * 8, 10, 5, "#333", 1) for i in range(2)) + "".join(circle(20, 72 + i * 9, 2.6, GOLD) for i in range(4)) + text(40, 34, "switches", 6.5, "#fff"))


def round_dash():
    return (circle(110, 60, 52, "#3a3d42", 'stroke="#111" stroke-width="2"') + circle(110, 60, 43, "#0a0d14")
            + line("M80.3,89.7 A42,42 0 1 1 139.7,89.7", "#2f86e0", 4, 'transform="translate(16.5 9) scale(.85)"') + line("M110,60 L132,40", "#ff5a3d", 3)
            + circle(110, 60, 4, "#fff") + text(110, 86, "1.28 inch", 8, "#9cf") + rect(100, 110, 20, 8, METAL, 2))


def nano():
    return (rect(16, 34, 188, 54, "#0f5c63", 3) + rect(8, 50, 20, 22, METAL, 2) + rect(136, 42, 52, 38, METAL, 2) + text(162, 64, "ESP32", 9, "#333")
            + rect(84, 48, 26, 26, DARK, 2) + "".join(circle(36 + i * 11.6, y, 2.6, GOLD) for i in range(15) for y in (39, 83)) + text(58, 64, "NANO", 9, "#fff", weight="bold"))


def imu():
    return (rect(50, 16, 120, 86, "#2458b3", 3) + circle(64, 30, 7, "#fff") + circle(156, 30, 7, "#fff") + rect(94, 36, 32, 32, DARK, 2) + text(110, 56, "MPU", 9, "#ddd")
            + "".join(circle(61 + i * 14, 92, 3.4, GOLD) + text(61 + i * 14, 84, n, 4.6, "#fff") for i, n in enumerate("VCC GND SCL SDA XDA XCL AD0 INT".split())))


def pigtail():
    colours = (bb.RED, bb.BLACK, bb.YELLOW, bb.WHITE, "#159a6c", "#2563eb")
    out = [rect(20, 38, 26, 44, "#f4f1e6", 2, 'stroke="#999"')] + [rect(12, 43 + i * 6.2, 9, 2.4, METAL) for i in range(6)]
    for i, colour in enumerate(colours):
        d = f"M46,{44 + i * 6.2:.1f} C100,{44 + i * 6.2:.1f} 120,{15 + i * 18} 186,{15 + i * 18}"
        out += [line(d, "#777", 4) if colour == bb.WHITE else "", line(d, colour, 2.8), rect(186, 13.8 + i * 18, 16, 2.4, METAL)]
    return "".join(out) + text(33, 98, "6-pin SH1.0", 9)


def level_shifter():
    pads = "".join(circle(70 + i * 16, y, 3.6, GOLD) for i in range(6) for y in (26, 94))
    names = "".join(text(70 + i * 16, y, n, 5.6, "#fff") for y, row in ((39, "LV1 LV2 LV GND LV3 LV4"), (86, "HV1 HV2 HV GND HV3 HV4")) for i, n in enumerate(row.split()))
    chips = "".join(rect(68 + i * 23, 54, 12, 14, DARK, 1) for i in range(4))
    return rect(56, 14, 108, 92, "#1d5fa8", 3) + pads + names + chips + text(32, 34, "3.3V side", 9) + text(32, 94, "5V side", 9)


def duck():
    y, edge = "#ffd21f", 'stroke="#c99a00" stroke-width="1.6"'
    return (f'<ellipse cx="106" cy="108" rx="62" ry="6" fill="#e6eef5"/><path d="M48,74 C40,60 42,54 50,52 C60,66 74,68 88,64 C104,60 150,58 162,78 C166,98 146,108 104,108 C66,108 50,96 48,74 Z" fill="{y}" {edge}/>'
            + circle(138, 40, 25, y, edge) + rect(122, 56, 32, 14, y) + f'<path d="M84,78 C98,70 118,74 122,88 C108,98 90,94 84,78 Z" fill="#ffc400" {edge}/>'
            + '<path d="M160,38 C172,34 184,38 186,43 C180,50 168,52 159,48 Z" fill="#f47b20" stroke="#b9540c" stroke-width="1.4"/>'
            + circle(146, 33, 5, "#fff") + circle(147.5, 33, 2.8, "#111"))


def head_unit():
    grip = "".join(rect(x, y, 34, 12, DARK, 5, f'transform="rotate({a} {x + 17} {y + 6})"') for x, y, a in ((14, 40, 18), (172, 40, -18)))
    saw = "".join(f"L{84 + i * 6.5:.1f},{116 if i % 2 else 109} " for i in range(9))
    return (line("M38,50 C70,58 84,44 110,44 C136,44 150,58 182,50", "#8b9097", 6) + grip + f'<path d="M84,60 {saw}L136,60 Z" fill="#2b2f36"/>'
            + '<path d="M66,58 C70,26 150,26 154,58 C150,86 70,86 66,58 Z" fill="#2b2f36" stroke="#111"/>' + circle(110, 62, 19, "#fff6c9", 'stroke="#999" stroke-width="3"')
            + circle(96, 36, 8, "#fff", 'stroke="#111"') + line("M96,36 L100,31", "#d22", 1.6) + circle(124, 36, 8, "#fff", 'stroke="#111"') + line("M124,36 L120,31", "#d22", 1.6)
            + circle(56, 66, 6, "#ffae00", 'stroke="#a56b00"') + circle(164, 66, 6, "#ffae00", 'stroke="#a56b00"') + text(178, 113, "cut here", 9, "#c22"))


# name: (what it is, how to draw it, the part of the drawing to show)
SMALL = (0, 0, 220, 120)
PARTS = {
    "mega": ("ELEGOO Mega 2560 R3", mega, (0, 0, 400, 200)),
    "breakout": ("GeeekPi terminal breakout for the Mega", breakout, (26, 40, 528, 216)),
    "power-module": ("MB102 breadboard power module", lambda: bb.module(False), (510, 330, 150, 206)),
    "adaptor": ("9V 1A mains adaptor", adaptor, SMALL),
    "usb-cable": ("USB A-to-B cable", usb_cable, SMALL),
    "breadboard": ("Full-size breadboard, 63 columns", lambda: bb.breadboard(first=5), (bb.BX - 4, bb.BY - 4, bb.BW + 8, bb.BH + 8)),
    "breadboard-half": ("Half-size breadboard, 30 columns", lambda: bb.breadboard(bb.HX, bb.HY, bb.HW, 30, 5, "bar:"), (bb.HX - 4, bb.HY - 4, bb.HW + 8, bb.BH + 8)),
    "relay-board": ("ELEGOO 8-channel 5V relay board", relay, (bb.RX - 4, bb.RY - 4, bb.RW + 8, bb.RH + 8)),
    "key-switch": ("Key switch", lambda: bb.key_switch(False), (bb.KX - 60, bb.KY - 52, 120, 104)),
    "buttons": ("Push buttons with coloured caps", buttons, (bb.at("bar:e30")[0] - 10, bb.at("bar:e1")[1] - 16, 290, 50)),
    "leds": ("LEDs: red, yellow, green, blue and white", leds, (bb.at("e59")[0] - 6, bb.at("e1")[1] - 42, 278, 60)),
    "resistor-220": ("220 ohm resistor: red, red, black, black, brown", resistor(REDB, REDB, BLK, BLK, BROWN), (bb.at("c51")[0], bb.at("c1")[1] - 12, 76, 24)),
    "resistor-10k": ("10k resistor: brown, black, black, red, brown", resistor(BROWN, BLK, BLK, REDB, BROWN), (bb.at("c51")[0], bb.at("c1")[1] - 12, 76, 24)),
    "resistor-10": ("10 ohm resistor: brown, black, black, gold, brown", resistor(BROWN, BLK, BLK, GOLDB, BROWN), (bb.at("c51")[0], bb.at("c1")[1] - 12, 76, 24)),
    "resistor-1k": ("1k resistor: brown, black, black, brown, brown", resistor(BROWN, BLK, BLK, BROWN, BROWN), (bb.at("c51")[0], bb.at("c1")[1] - 12, 76, 24)),
    "resistor-2k": ("2k resistor: red, black, black, brown, brown", resistor(REDB, BLK, BLK, BROWN, BROWN), (bb.at("c51")[0], bb.at("c1")[1] - 12, 76, 24)),
    "jumpers-male": ("Male-to-male jumper wires", wires("mm"), SMALL),
    "jumpers-female": ("Female-to-male jumper wires", wires("fm"), SMALL),
    "buzzer": ("Active buzzer", buzzer, SMALL),
    "motor": ("DC motor and fan blade", motor, SMALL),
    "diode": ("1N4007 diode, with a stripe at one end", diode, (0, 20, 220, 76)),
    "lcd": ("LCD1602 display", lcd, (4, 4, 220, 108)),
    "potentiometer": ("10k potentiometer", pot, SMALL),
    "pn532": ("PN532 NFC and RFID board", pn532, SMALL),
    "imu": ("GY-521 motion sensor", imu, SMALL),
    "head-unit": ("The front end of a toy motorcycle, sawn off", head_unit, SMALL),
    "duck": ("Rubber duck", duck, SMALL),
    "round-dash": ("Waveshare round touch display", round_dash, SMALL),
    "pigtail": ("6-pin SH1.0 pigtail cable", pigtail, SMALL),
    "level-shifter": ("BSS138 4-channel level shifter", level_shifter, SMALL),
    "nano-esp32": ("Arduino Nano ESP32", nano, SMALL),
}


def draw(name):
    title, body, (x, y, w, h) = PARTS[name]
    k = 480 / w
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}" '
            f'width="480" height="{h * k:.0f}" font-family="Helvetica, Arial, sans-serif" role="img"><title>{title}</title>'
            + rect(x, y, w, h, "#fff") + body() + "</svg>\n")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in PARTS:
        with open(os.path.join(OUT, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(draw(name))
    print(f"drew {len(PARTS)} parts in docs/parts")
