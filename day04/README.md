# Day 4 – Handlebar controls: a tap, a press and a hold

Today the bike gets its handlebars: five buttons, and a controller that can tell a tap from a press from a hold. The heated grips come back too, and this time you don't have to keep your finger on them.

```bash
./day04/teach.sh --dry-run    # read it all first
./day04/teach.sh              # then do it
```

**Waiting for buttons?** Steps 1 to 19 only need the one that's been on the bench since Day 2. When the rest turn up, carry on with `./day04/teach.sh --from 20`.

## What's on the bench today

| Part | How many | What it plays |
|---|---|---|
| Day 3's bench, still wired | 1 | battery, earth, ignition and the AUX2 circuit |
| GeeekPi Mega 2560 terminal breakout | 1 | the mo.unit's terminal blocks, pins straightened and back on |
| Push button with four legs, 6 mm or 12 mm | 5 | left, right, light, start, horn |
| Half-size breadboard | 1 | the handlebars |
| Male-to-male jumper wires | 11 | 5 signals, 5 button earths, 1 earth for the board |

The kit's only got the one big breadboard. The Pi Hut's Let it Glow calendar came with two half-size ones, and it's already lent this project a button.

## The theory, with a brew

**Let go is HIGH, pressed is LOW.** `INPUT_PULLUP` switches on a resistor inside the Mega that holds the pin HIGH, and the button joins it to earth. It's Day 3's key the other way up. It means one wire to the Mega, one to earth, no resistor, and every button can share the same earth.

**One press isn't one press.** The metal inside a button bounces when it lands. It's over in a few thousandths of a second, but the Mega's looking thousands of times a second, so it sees a string of presses. Debouncing means not believing the pin until it's held still for 30 ms.

**Tap, press, hold, double.** A mo.unit gets a lot out of a few buttons by timing your thumb. These are ours:

| | How long | What it'll do on Day 5, on an indicator button |
|---|---|---|
| tap | under 250 ms | lane change, three flashes |
| press | 250 ms to 1 second | on, and cancels itself |
| hold | 1 second or more | on until you cancel it |
| double | two taps, 400 ms apart at most | nothing. It's for stopping the engine, on Day 8 |

## Building it

Everything unplugged before any wiring. The faded wires in each picture are the ones already fitted.

### The breakout goes back on (step 6)

Six wires come out of the Mega's sockets and go in the screw terminals. Their other ends stay put.

| | Terminal | The wire to |
|---|---|---|
| 1 | GND | main board's EARTH `-` rail |
| 2 | 5V | a63 |
| 3 | 22 | a61, the key |
| 4 | 32 | a52, the AUX2 button |
| 5 | 6 | a42, the AUX2 lamp |
| 6 | 40 | IN1 on the relay board |

![A map of the breakout's eight terminal blocks, with the six terminals in use coloured and numbered](../docs/wiring/day04-step06.svg)

Then turn the key before going any further. If Day 3 still works, the breakout's fine. No breakout? Leave the wires in the Mega's sockets: the labels are the same.

### Earth the handlebars (step 22)

Turn the small board so row a is at the top and column 30 is on the left.

| | From | To |
|---|---|---|
| 1 | main board, top EARTH `-` rail near the power module | handlebar board, bottom `-` rail |

![A half-size breadboard beside the Mega and its breakout, with one black wire joining its bottom minus rail to the main board's earth rail](../docs/wiring/day04-step22.svg)

### The five buttons (step 23)

Each one goes across the middle gap. I've given every button a colour, and its earth and signal wires both match it. Red's kept for power, 5V or 3.3V, and black's for earth, so no button gets a red one. Use whatever other colours you've got, but count the columns twice.

The caps on mine are yellow for LEFT, blue for RIGHT, black for LIGHT, green for START and red for HORN. They came in a box of mixed ones, so they don't match the wires.

| | Button | Legs in columns | Earth wire |
|---|---|---|---|
| 1 | LEFT | 29 and 27 | yellow, j27 to the bottom `-` rail |
| 2 | RIGHT | 23 and 21 | white, j21 to the bottom `-` rail |
| 3 | LIGHT | 17 and 15 | green, j15 to the bottom `-` rail |
| 4 | START | 11 and 9 | grey, j9 to the bottom `-` rail |
| 5 | HORN | 5 and 3 | orange, j3 to the bottom `-` rail |

![Five buttons along the handlebar board, each with a short wire in its own colour from its bottom right leg to the minus rail](../docs/wiring/day04-step23.svg)

### The five signals (step 24)

| | From | To | Button | Colour |
|---|---|---|---|---|
| 1 | Mega D23 | a29 | LEFT | yellow |
| 2 | Mega D24 | a23 | RIGHT | white |
| 3 | Mega D25 | a17 | LIGHT | green |
| 4 | Mega D26 | a11 | START | grey |
| 5 | Mega D27 | a5 | HORN | orange |

![Five coloured wires from the breakout's terminals 23 to 27 to the top left leg of each button](../docs/wiring/day04-step24.svg)

The pictures show the breakout on top of the Mega. Those five are the terminals marked 23 to 27, in a row next to the key's 22. No breakout? The Mega's own sockets have the same numbers.

The two wires on each button are on opposite corners. The legs are joined in pairs inside, and opposite corners are never the same pair. So a button's signal and earth are never in the same column: they're two apart, `a29` and `j27`. In the same column, it's most likely pressed for good.

The same thing as a [WireViz diagram](../docs/wiring/day04.svg), if you prefer boxes and lines.

## The code

| Sketch | What it does | New idea |
|---|---|---|
| [`bench/bounce`](bench/bounce/bounce.ino) | Counts how many times the contact moves in one press, and `status` gives the worst so far | bounce, measured on your own button |
| [`firmware/loom`](../firmware/loom/loom.ino) | The controller, now with buttons | what you meant, not just what the pin did |

**Only one of them's on the Mega at a time.** While `bounce` is on there the key's dead: no click, no ignition LED and no AUX2 lamp. The battery lamp stays lit because it doesn't need the Mega. The key comes back when the controller goes on at step 15.

```cpp
if (length >= TAP_MS) return Event::Press;
if (second_) return Event::Double;
return Event::Tap;
```

**The timing's kept away from the pins.** [`button.cpp`](../firmware/loom/src/button.cpp) gets told up or down and what time it is, same trick as the ignition. So the Mac can test a button that bounces, and one let go a millisecond too soon.

**A hold doesn't wait for you to let go.** It's reported the moment you've held for a second. A double comes after its first tap has already been reported, because waiting to see if there's another would make every tap feel late.

The grips are the first thing a button works. Press AUX2 with the key on and the lamp stays on until you press it again. Key off, grips off.

There are new commands on the console:

| Command | What it does |
|---|---|
| `press left` | holds the button down, no wiring needed |
| `press left 100` | the same, and lets go after 100 ms |
| `release left` | lets go |
| `status` | now has every button, and `AUX2=` for the grips |

The buttons are `left`, `right`, `light`, `start`, `horn` and `aux2`.

![Everything running: key on, the ignition LED and the AUX2 lamp lit, and five buttons on the handlebar board](../docs/wiring/day04-step26.svg)

## Breaking it on purpose

| Do this | What should happen | Why |
|---|---|---|
| Pull the handlebar board's earth wire | all five buttons dead, AUX2 still works | they share one way home, and AUX2's got its own |
| Move LEFT's signal wire from a29 to the `-` rail | `left: hold` with nobody touching it, and `LEFT=1` for good | a chafed wire touching the frame looks just like a pressed button |

![The handlebar board's earth wire pulled out, so none of its five buttons has a path to earth](../docs/wiring/day04-step27.svg)

![LEFT's signal wire moved from the button to the handlebar board's minus rail](../docs/wiring/day04-step28.svg)

## Try it without the bench

Run `make sim`, then open one of these from `tmp/sim/` in [Velxio](https://velxio.dev), a simulator that runs in the browser. [How to open it](../README.md#virtual-benches) is in the main README.

| File | What's on the Mega |
|---|---|
| `day04-loom.zip` | the controller, as it was at the end of Day 4 |

Slide the key across first, then press and hold the buttons with the mouse and watch the serial monitor. The console commands work as well.

**There's no bounce.** Velxio's buttons make contact once, cleanly, so there's no file for the `bounce` sketch. That half of today needs a real button.

The handlebars get a full-size breadboard, because Velxio hasn't got a half-size one. Only columns 1 to 30 are used. Both faults in the table above can be tried here.

## Somewhere to put it all

I started on a really useful box lid, with the Mega, breadboards, relay board and key all on it, so the lot moves in one go. It's since gone onto a repair mat with compartments for the parts. Anything flat with a lip would do.

## Things that tripped me up

**The 5V screw on the breakout was loose.** The battery lamp was lit, but turning the key did nothing, and `status` said `LOCK=0` with the key on or off. The Mega's 5V feeds the key and the relay board's signal side, so one loose screw took out both.

**Then the resistor on D22 smoked.** With the 5V back, the blue light came on and so did the smoke. It should have been a 10 kΩ and I'd fitted a 10 Ω back on Day 3. The only difference to look at is the fourth stripe, red or gold. The Mega survived.

**I thought the key had died again.** It hadn't. The bounce sketch only looks at one button, so while it's on there the key does nothing. Every upload step now says what works and what stops.

**The upload said `Resource busy` and hung.** The monitor was still open, and only one program can have the Mega's port. Ctrl-C in the monitor sorts it. Uploads now check first and tell you.

**Both of a button's wires in one column.** With the handlebar board wired up and no buttons on it yet, a photo showed HORN's signal and earth both in column 1. A real button there would've been pressed for good.

**The buttons still hadn't come.** So I did the handlebar half with a jumper wire, touched across where each button goes. Then they turned up, a whole box of them with coloured caps, and went in where the jumper had been. All five work. The AUX2 button's been swapped for one as well.

## What's next

Day 5 is indicators and hazards: amber lamps, two more relays, and a flasher that never stops to wait.

## References

- [Arduino: digital pins and `INPUT_PULLUP`](https://docs.arduino.cc/learn/microcontrollers/digital-pins/)
- [motogadget mo.unit manual](https://manuals.motogadget.com/mo-unit/en/)
- [Pin map](../docs/wiring/pin-map.md)
- [Wokwi elements](https://github.com/wokwi/wokwi-elements): the Mega in the pictures
- [Design](../docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md)

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
