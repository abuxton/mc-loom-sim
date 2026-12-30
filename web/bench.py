"""Each day's bench for the simulator: the picture, and what's joined to what.

Both come from tools/breadboard.py, the lists that draw the wiring pictures, so a wire
moved there moves here too. build.py writes the result to web/bench/dayNN.json. In the
picture, whatever can change is drawn both ways, and the player shows one or the other.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import breadboard as bb  # noqa: E402

WIRED = {2: 15, 3: 21, 4: 24, 5: 23}      # each day's step with everything fitted
LAMPS = {"BATT_LED": "Battery lamp", "AUX_LED": "AUX2 lamp", "IGN_LED": "Ignition lamp", "TELL_LED": "Tell-tale",
         "FRONT_LEDS-0": "Front left", "FRONT_LEDS-1": "Front right", "REAR_LEDS-0": "Rear left", "REAR_LEDS-1": "Rear right"}
WIRE_COLOURS = {bb.RED: "red", bb.BLACK: "black", bb.YELLOW: "yellow", bb.ORANGE: "orange", bb.WHITE: "white",
                "#159a6c": "green", "#777": "grey", "#d1478c": "pink", "#7c3aed": "purple", "#0891b2": "blue"}
# Faults that move a wire instead of pulling it out: (name, label, the wire, where it goes instead)
MOVES = {2: [("dead-rail", "The battery lamp's red wire, moved to the IGN rail", "BATT_JUMPER", "DEAD_JUMPER")],
         4: [("chafed", "LEFT's yellow wire, moved to earth", "BAR_SIGNALS-0", "CHAFED")]}


def _names():
    names = {}
    for name, value in vars(bb).items():
        if isinstance(value, dict) and "joins" in value:
            names.setdefault(id(value), name)
    for name in ("BAR_BUTTONS", "BAR_EARTHS", "BAR_SIGNALS", "TURN_SIGNALS", "TURN_FEEDS", "FRONT_LEDS", "REAR_LEDS",
                 "FRONT_RES", "REAR_RES", "LINKS", "LAMP_FEEDS"):
        for i, value in enumerate(getattr(bb, name)):
            names.setdefault(id(value), f"{name}-{i}")
    return names


NAMES = _names()


def net(place):
    """The strip of metal a hole belongs to. Holes on one strip are joined already."""
    if place.startswith(("mega:", "relay:", "key:")):
        return {"relay:GND2": "relay:GND", "relay:VCC2": "relay:VCC"}.get(place, place)
    board, hole = place.split(":") if ":" in place else ("main", place)
    row, col = bb.split(hole, 63 if board == "main" else 30)
    if len(row) > 1:                       # the power module joins the main board's two - rails
        return {"top+": "BATT", "bot+": "IGN"}.get(row, "EARTH") if board == "main" else f"{board}:{row}"
    return f"{board}:{col}{'top' if row in 'abcde' else 'bottom'}"


def end(place):
    """A wire's end, in words."""
    if place.startswith("mega:"):
        pin = place[5:]
        return f"Mega {pin if pin in ('GND', '5V') else 'D' + pin}"
    if place.startswith("relay:"):
        name = place[6:]
        return re.sub(r"^(COM|NO)(\d)$", r"K\2 \1", name)
    if place.startswith("key:"):
        return "the key"
    board, hole = place.split(":") if ":" in place else ("main", place)
    where = {"main": "", "bar": "handlebar board ", "lamp": "lamp board "}[board]
    if hole[:3] in ("top", "bot"):
        rail = {"top+": "BATT", "bot+": "IGN"}.get(hole[:4], "earth") if board == "main" else "earth"
        return f"{where}{rail} rail"
    return where + hole


def both(kind, name, off, on, extra=""):
    return f'<g data-{kind}="{name}"{extra}><g class="is-off">{off}</g><g class="is-on">{on}</g></g>'


def relay_change(k):
    """What changes on the relay board when relay k is on: the arm in the printed symbol, and its light."""
    x = bb.RX + 17 + (k - 1) * 60.2
    y = bb.RY
    arm = lambda tip, colour, width: f'<path d="M{x + 27.5:.1f},{y + 13} L{x + tip:.1f},{y + 7}" stroke="{colour}" stroke-width="{width}"/>'
    moved = arm(21, "#0b5f8f", 3) + f'<path d="M{x + 8:.1f},{y + 7} h12" stroke="#fff" stroke-width="1.3"/>' + arm(34, "#ffe34d", 1.6)
    light = (f'<circle cx="{x + 14:.1f}" cy="{y + 148}" r="9" fill="#f44" opacity=".45"/>' + bb.rect(x + 9, y + 145, 10, 6, "#ff4a3d", 1))
    return both("relay", k, "", moved) + both("order", k, "", light)


def bench(day):
    if day == 1:
        return {"day": 1, "svg": picture("0", (40, 44, 440, 222), [mega()]), "parts": [], "relays": [], "moves": [],
                "battery": False, "key": False}
    step = bb.DAYS[day][WIRED[day]]
    terminals, moves = step.get("terminals", False), MOVES.get(day, [])
    fitted = step["parts"] + [getattr(bb, new) for *_, new in moves]
    parts, drawn = [], []
    order = {"button": 0, "led": 1, "resistor": 2, "wire": 3}
    for p in sorted(fitted, key=lambda p: order[p["kind"]]):
        name, (a, b) = NAMES[id(p)], p["joins"]
        part = {"id": name, "kind": p["kind"], "a": net(a), "b": net(b)}
        spare = p not in step["parts"]
        if p["kind"] == "wire":
            points = bb.on_breakout(p) if terminals and a.startswith("mega:") else [a, *p.get("via", []), b]
            part["label"] = f"{WIRE_COLOURS[p['colour']].capitalize()} wire, {end(a)} to {end(b)}"
            path = re.search(r' d="([^"]+)"', bb.wire(points, p["colour"]))[1]
            hit = "" if spare else f'<path d="{path}" class="hit" fill="none" stroke="transparent" stroke-width="9"/>'
            drawn.append(both("wire", name, bb.wire(points, p["colour"]) + hit, bb.wire(points, p["colour"], dashed=True) + hit,
                              ' class="spare"' if spare else ""))
        elif p["kind"] == "led":
            part["label"] = LAMPS[name]
            drawn.append(both("led", name, bb.led(a, b, p["colour"], False), bb.led(a, b, p["colour"], True)))
        elif p["kind"] == "resistor":
            part["label"] = f"Resistor, {end(a)} to {end(b)}"
            art = bb.resistor(a, b, p.get("bands", ("#d11", "#d11", "#000", "#000", "#7a3b10")))
            drawn.append(both("wire", name, art, f'<g opacity=".25">{art}</g>'))
        else:
            part["label"] = "AUX2" if name == "BUTTON" else bb.BARS[int(name[-1])][0]
            part["cap"] = p["cap"]
            x, y = ((m + n) / 2 for m, n in zip(bb.at(a), bb.at(b)))
            art = bb.button(p["joins"], p["cap"])
            drawn.append(both("button", name, art, art + f'<circle cx="{x}" cy="{y}" r="10" fill="none" stroke="#0b57d0" stroke-width="3"/>'))
        if spare:
            part["spare"] = True
        parts.append(part)

    base = [bb.breakout_board(step["parts"]) if terminals else mega(), bb.breadboard(),
            both("battery", "on", bb.module(False), bb.module(True))]
    relays = []
    if step.get("relay"):
        relays = [1, *step.get("turns", {})]
        base += [bb.relay_board(False, False, step.get("turns", ())), *map(relay_change, relays)]
    if step.get("bars"):
        base.append(bb.breadboard(bb.HX, bb.HY, bb.HW, 30, 5, "bar:"))
    if step.get("lamps"):
        base.append(bb.breadboard(bb.LX, bb.LY, bb.HW, 30, 5, "lamp:"))
    if step.get("key"):
        base.append(both("key", "on", bb.key_switch(False), bb.key_switch(True)))

    x = bb.at("a18" if relays else "a16")[0] - 8
    tag, low = bb.tag, bb.BY + bb.BH + 13
    tags = [tag(x, bb.BY - 9, "BATT + 5V", bb.RED), tag(x - 78, bb.BY - 9, "EARTH −", "#2563c9"), tag(x - 78, low, "EARTH −", "#2563c9"),
            both("rail", "ign", tag(x, low, "IGN + dead", "#777"), tag(x, low, "IGN + live", "#15803d"))]
    if not terminals:
        for pin, name, dx, dy, colour in (("32", "D32", -22, 2, bb.YELLOW), ("6", "D6", 0, 17, bb.ORANGE), ("GND", "GND", -22, 2, bb.BLACK)):
            px, py = bb.at(f"mega:{pin}")
            tags.append(tag(px + dx, py + dy, name, colour, "#fff" if pin == "GND" else "#000"))
        if relays:
            for pin, name, dy, colour in (("5V", "5V", -3, "#d1478c"), ("22", "D22", 5, "#0891b2"), ("40", "D40", 2, "#7c3aed")):
                px, py = bb.at(f"mega:{pin}")
                tags.append(tag(px - 22, py + dy, name, colour))
    if step.get("bars"):
        tags.append(tag(bb.at("bar:a3")[0], bb.HY + bb.BH + 26, "EARTH −", "#2563c9"))
        for name, pin, col, colour in bb.BARS:
            tags += [tag(bb.at(f"bar:a{col - 1}")[0], bb.HY + bb.BH + 10, name, "#444"),
                     tag(bb.at(f"bar:a{col}")[0], bb.HY - 9, f"D{pin}", colour, "#000" if colour == bb.WHITE else "#fff")]
    if step.get("tell"):
        tags.append(tag(bb.at("a47")[0], bb.at("f47")[1] + 4, "TELL-TALE", "#444"))
    if step.get("lamps"):
        tags.append(tag(bb.at("lamp:a16")[0], bb.LY + bb.BH + 11, "EARTH −", "#2563c9"))
        for name, col, *_ in bb.SIDES:
            px = bb.at(f"lamp:a{col - 7}")[0]
            tags += [tag(px, bb.LY + 76, f"FRONT {name}", "#444", size=7), tag(px, bb.LY + 119, f"REAR {name}", "#444", size=7)]

    left, width = step.get("view", (10, 730))
    top = step.get("top", 30) + (24 if terminals else 0)
    bottom = bb.RY + bb.RH + 42 if relays else bb.BY + bb.BH + 28
    return {"day": day, "svg": picture(day, (left, top, width, bottom - top), base + drawn + tags), "parts": parts, "relays": relays,
            "battery": True, "key": bool(step.get("key")),
            "moves": [{"id": i, "label": label, "pull": old, "add": new} for i, label, old, new in moves]}


def mega():
    """Wokwi's Mega, licence comment and all, with an L light that can come on."""
    art = (Path(bb.HERE) / "art/arduino-mega.svg").read_text(encoding="utf-8")
    art = re.sub(r"<svg ", f'<svg x="{bb.MX}" y="{bb.MY}" ', art, count=1)
    x, y = bb.MX + 118.2, bb.MY + 54.6
    return art + both("led", "L", "", f'<circle cx="{x}" cy="{y}" r="10" fill="#ff9a1f" opacity=".5"/>' + bb.rect(x - 3, y - 2.6, 6, 5.2, "#ffc04d", 1))


def picture(day, view, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{" ".join(map(str, view))}" '
            'font-family="Helvetica, Arial, sans-serif">' + "".join(body) + "</svg>")
