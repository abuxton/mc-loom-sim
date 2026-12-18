# Diagram styles for Day 01

Three ways to draw the same loom. Switch the tabs to compare; on the restyled
diagrams, hover over or tap a wire to trace it from end to end.

Day 01 is only the Mega on a USB cable, so the second set of tabs draws a small
indicator circuit as well, to show how each style copes with more wires.

## Day 01: the Mega on USB

=== "Current WireViz"

    <div class="plain-img" markdown>
    ![Day 01 as make wiring draws it today](assets/diagrams/day01-current.svg)
    </div>

    What `make wiring` draws today, straight from `docs/wiring/day01.yaml`.
    Parts new today are filled pale yellow.

=== "Restyled WireViz"

    <div class="loom-svg" data-src="assets/diagrams/day01-styled.svg"></div>

    The same `day01.yaml`, drawn by `tools/restyle.py` with the theme in
    `website/loom-theme.yaml`: Inter type, a picture of each board, colour names
    written out, and a yellow title bar for the parts new today.

=== "Wokwi"

    <div class="loom-wokwi" data-src="wokwi/day01/diagram.json" data-demo="flasher"></div>
    <p class="wokwi-note">The L LED flashes at indicator speed, as Day 01's flasher sketch does.</p>

    A breadboard picture drawn from [`diagram.json`](wokwi/day01/diagram.json)
    with Wokwi's own parts. Load that file and
    [`sketch.ino`](wokwi/day01/sketch.ino) into a new Mega project on
    [wokwi.com](https://wokwi.com) to run the real sketch in the simulator.
    Wokwi can't draw the laptop or the USB cable, so Day 01 is the board and the
    empty breadboard that every later day builds on.

## With more wires: an indicator sample

!!! note "Style sample, not a real day"
    Two indicator buttons and the green tell-tale, on the pins from the pin map.
    It's stacked on Day 01 as if it were the next day, only to compare the styles.

=== "Current WireViz"

    <div class="plain-img" markdown>
    ![The sample in today's style](assets/diagrams/preview-plain.svg)
    </div>

=== "Restyled WireViz"

    <div class="loom-svg" data-src="assets/diagrams/preview-styled.svg"></div>

=== "Wokwi"

    <div class="loom-wokwi" data-src="wokwi/preview-indicators/diagram.json" data-demo="indicators"></div>
    <p class="wokwi-note">Press Left or Right.</p>

    Everything sits in a full-size breadboard, as on the bench: the buttons
    straddle the centre channel, the resistor and LED plug into the top half,
    and ground runs along the blue rails.
    The buttons work here: press one to start the tell-tale flashing and again to
    cancel it. On wokwi.com, [`sketch.ino`](wokwi/preview-indicators/sketch.ino)
    does the same on the simulated Mega.

## How they compare

| | Current WireViz | Restyled WireViz | Wokwi |
|---|---|---|---|
| Shows | every pin, wire colour and note | the same, easier to read | what's on the bench |
| Drawn from | `dayNN.yaml` | the same `dayNN.yaml` | a `diagram.json` per day |
| Extra work per day | none | none | lay out parts and wires by hand |
| On the page | flat picture | trace a wire by hover or tap | press buttons; full simulation on wokwi.com |
| Can't show | what the parts look like | what the board looks like close up | the laptop, the USB cable, parts Wokwi has no model of |

The two aren't exclusive: the restyled WireViz diagram is the loom reference for
every day, and a Wokwi picture is a good "what you'll build" header on the days
with buttons, LEDs and relays.
