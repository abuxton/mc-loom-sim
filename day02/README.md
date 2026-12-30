# Day 2 – Bench, power and earth

First day with wires in it. Today the desk gets a battery, an earth and one working circuit, and then I break the earth on purpose to see what it looks like. By the end there's a lamp that runs with no Arduino involved, and a button that lights an LED through the Mega.

```bash
./day02/teach.sh --dry-run    # read it all first
./day02/teach.sh              # then do it
```

## What's on the bench today

| Part | How many | What it plays |
|---|---|---|
| Mega 2560, with the GeeekPi breakout | 1 | the mo.unit and its terminal blocks |
| MB102 breadboard power module | 1 | the battery |
| 9V 1A adaptor from the kit | 1 | feeds the power module |
| Big breadboard | 1 | the bench |
| LED, any colour | 2 | the battery lamp and the AUX2 lamp |
| 220 Ω resistor (red, red, black, black, brown) | 2 | one per LED |
| Push button | 1 | the AUX2 button |
| Jumper wires | a handful | the loom |

## The theory, with a brew

**Everything's a loop.** Out of the battery, through a switch, through the bulb, and back to the battery. On most bikes the way back is the earth: the frame and engine, plus some wire. So one bad earth can take out several things at once, and the fault can be nowhere near the bulb that's gone out.

**Why loads go to earth.** The switching happens on the live side, and the far end of each load goes straight to earth. That's how the relays will work from Day 3: relay, then lamp, then earth.

**The Mac can't run eight relays.** USB gives the Mega 500 mA at most. The kit's relay datasheet says 71.4 mA for a 5V coil. I'm assuming the 8-channel board's relays are the same type, so it's worth checking what's printed on them.

| Relays on | Coil current |
|---|---|
| 1 | 71 mA |
| 5 (ignition, low beam, an indicator, brake, horn) | 357 mA |
| 8 | 571 mA |

That's before a single lamp, and the Mega wants some too. So the bench gets its own supply.

**The power module's USB socket is an output.** This one nearly caught us. The design said to feed the module from a USB charger. ELEGOO's datasheet says, in red, not to: that socket is for powering other things. Power goes in through the round barrel socket, 6.5 to 9V with the centre positive, and the module makes 5V from it, up to 700 mA. The 9V never goes further than that socket.

**It'll get warm.** The module drops 9V to 5V by turning the difference into heat, so the more it feeds, the hotter it runs. Today's two LEDs are nothing. It's one to watch when the relays arrive.

**Join the earths, not the 5Vs.** The Mega's on USB and the bench is on the power module. They share one earth wire, or the Mega's signals have no way back. The two 5V supplies never touch, because then they'd be pushing against each other, and one of them is the Mac.

## Building it

Everything unplugged first. Same rule as the bike: battery off before you touch the loom.

The hole numbers match the pictures. Any empty columns will do, as long as the same things share a column. Each picture's drawn the way ELEGOO's datasheet shows it: column 63 on the left, the power module on the right.

### The power module (step 9)

- Top jumper on **5V**: that's the battery rail, BATT.
- Bottom jumper on **OFF**: that's the ignition rail, IGN, dead until Day 3's relay feeds it.
- `+` lines up with red and `-` with blue, on both sides.
- The two `-` rails are the same earth. The module joins them.

![The breadboard with the power module on its right-hand end: the top jumper on 5V, the bottom jumper on OFF](../docs/wiring/day02-step09.svg)

### The battery lamp (steps 10 and 11)

No Mega involved.

| | From | To |
|---|---|---|
| 1 | BATT `+` rail | a28 (red jumper) |
| 2 | LED long leg in e28 | LED short leg in e26 |
| 3 | a26 | EARTH `-` rail, through 220 Ω |

![The battery lamp: a red jumper from the BATT rail to a28, the LED in e28 and e26, and the resistor from a26 to the EARTH rail](../docs/wiring/day02-step10.svg)

With the adaptor in and the button pressed:

![The same circuit powered: the module's green light and the LED are both lit](../docs/wiring/day02-step11.svg)

### The dead rail (step 12)

![The red jumper moved from the BATT rail to the IGN rail at the bottom, and the LED dark](../docs/wiring/day02-step12.svg)

### The button and the AUX2 lamp (step 15)

Everything off again, then:

| | From | To |
|---|---|---|
| 1 | Mega GND | EARTH `-` rail |
| | button | across the gap: columns 52 and 50, rows e and f |
| 2 | Mega D32 | a52, one leg of the button |
| 3 | j50, the leg diagonally opposite | bottom EARTH `-` rail |
| 4 | Mega D6 | a42 |
| 5 | AUX2 LED long leg in e42 | short leg in e40 |
| 6 | a40 | EARTH `-` rail, through 220 Ω |

Nothing goes to the Mega's 5V terminal. The picture shows the bare Mega so you can see the pins. With the breakout fitted, use the screw terminal with the same label.

![The whole Day 2 bench: the Mega above the breadboard, with GND, D32 and D6 wired to the earth rail, the button and the AUX2 lamp](../docs/wiring/day02-step15.svg)

The same thing as a [WireViz diagram](../docs/wiring/day02.svg), if you prefer boxes and lines.

D32 and D6 are the AUX2 pins from the [pin map](../docs/wiring/pin-map.md), the spare circuit I'm calling heated grips. Both stay put for the rest of the build.

## The code

| Sketch | What it does | New idea |
|---|---|---|
| [`bench/button_led`](bench/button_led/button_led.ino) | Hold the button, the lamp lights, serial counts the presses, and `status` says what the pins are doing | `INPUT_PULLUP` |

```cpp
pinMode(AUX2_BUTTON, INPUT_PULLUP);
bool pressed = digitalRead(AUX2_BUTTON) == LOW;
```

**Pressed is LOW.** The Mega holds the pin HIGH through a resistor inside the chip, and the button joins it to earth. It reads backwards until you've seen it a few times. The mo.unit's button inputs switch to earth as well.

If the count jumps by two for one press, that's the contacts bouncing. Day 4 sorts it out.

## Breaking it on purpose

| Do this | What should happen | Why |
|---|---|---|
| Move the red jumper to the ignition rail | dark | nothing feeds that rail yet: that's the key out |
| Pull the battery lamp's resistor off the earth rail | dark, with 5V still on the feed | an earth fault |
| Pull the wire between Mega GND and the earth rail | battery lamp stays lit; button and AUX2 lamp both stop | two faults, one shared earth |

![The shared earth pulled out: the battery lamp is still lit, and the AUX2 lamp is dark](../docs/wiring/day02-step22.svg)

The last one's the reason for the whole project, really. Two things stop working, neither of them is broken, and the answer is the wire they share.

## Try it without the bench

Run `make sim`, then open one of these from `tmp/sim/` in [Velxio](https://velxio.dev), a simulator that runs in the browser. [How to open it](../README.md#virtual-benches) is in the main README.

| File | What's on the Mega |
|---|---|
| `day02-button_led.zip` | the button and the AUX2 lamp |

**The battery is three AA cells.** Velxio hasn't got the power module, and its own power supply earths itself, so pulling the shared earth would do nothing. Three AAs make 4.5V, so the battery lamp's a touch dimmer.

Velxio counts columns from the left, so the breadboard looks back to front next to these pictures. The hole numbers are the same.

All three faults in the table above can be tried here. Delete the wire, or drag its end somewhere else. For the last one it's the black wire from the Mega's GND to the top `-` rail: the battery lamp should stay lit while the button and the AUX2 lamp both stop.

## Things that tripped me up

_To fill in after doing the day._

## What's next

Day 3 is the ignition: the key switch, the relay board, and the first proper firmware. The first relay's job is to feed that dead ignition rail.

## References

- ELEGOO's Mega kit download: the *Breadboard Power Supply Module* and *SRD-05VDC-SL-C Relay* datasheets
- [Arduino: digital pins and INPUT_PULLUP](https://docs.arduino.cc/learn/microcontrollers/digital-pins/)
- [Arduino Mega 2560 Rev3](https://docs.arduino.cc/hardware/mega-2560/)
- [Pin map](../docs/wiring/pin-map.md)
- [Wokwi elements](https://github.com/wokwi/wokwi-elements): the Mega in the pictures
- [Design](../docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md)

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
