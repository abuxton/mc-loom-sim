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

**The power module.** One side's jumper on 5V, the other on **OFF**. The 5V side is the battery rail. The OFF side is the ignition rail, dead until Day 3's relay feeds it. Line up `-` with blue and `+` with red on both sides.

**The battery lamp.** No Mega involved.

| From | To |
|---|---|
| BATT `+` rail | LED long leg |
| LED short leg | an empty row |
| the same row | 220 Ω, then EARTH `-` rail |

**The button and the AUX2 lamp.** Everything off again, then:

| From | To |
|---|---|
| Mega GND | EARTH rail |
| Mega D32 | button, one leg |
| button, the leg diagonally opposite | EARTH rail |
| Mega D6 | AUX2 LED long leg |
| AUX2 LED short leg | an empty row |
| the same row | 220 Ω, then EARTH rail |

Nothing goes to the Mega's 5V terminal.

![Day 2 wiring: the power module feeding a battery rail and an earth rail, a battery lamp between them, and the Mega joined to the earth rail with the AUX2 button on D32 and the AUX2 lamp on D6](../docs/wiring/day02.svg)

D32 and D6 are the AUX2 pins from the [pin map](../docs/wiring/pin-map.md), the spare circuit I'm calling heated grips. Both stay put for the rest of the build.

## The code

| Sketch | What it does | New idea |
|---|---|---|
| [`bench/button_led`](bench/button_led/button_led.ino) | Hold the button, the lamp lights, and serial counts the presses | `INPUT_PULLUP` |

```cpp
pinMode(AUX2_BUTTON, INPUT_PULLUP);
bool pressed = digitalRead(AUX2_BUTTON) == LOW;
```

**Pressed is LOW.** The Mega holds the pin HIGH through a resistor inside the chip, and the button joins it to earth. It reads backwards until you've seen it a few times. The mo.unit's button inputs switch to earth as well.

If the count jumps by two for one press, that's the contacts bouncing. Day 4 sorts it out.

## Breaking it on purpose

| Do this | What should happen | Why |
|---|---|---|
| Move the battery lamp to the ignition rail | dark | nothing feeds that rail yet: that's the key out |
| Pull the battery lamp's resistor off the earth rail | dark, with 5V still on the feed | an earth fault |
| Pull the wire between Mega GND and the earth rail | battery lamp stays lit; button and AUX2 lamp both stop | two faults, one shared earth |

The last one's the reason for the whole project, really. Two things stop working, neither of them is broken, and the answer is the wire they share.

## Things that tripped me up

_To fill in after doing the day._

## What's next

Day 3 is the ignition: the key switch, the relay board, and the first proper firmware. The first relay's job is to feed that dead ignition rail.

## References

- ELEGOO's Mega kit download: the *Breadboard Power Supply Module* and *SRD-05VDC-SL-C Relay* datasheets
- [Arduino: digital pins and INPUT_PULLUP](https://docs.arduino.cc/learn/microcontrollers/digital-pins/)
- [Arduino Mega 2560 Rev3](https://docs.arduino.cc/hardware/mega-2560/)
- [Pin map](../docs/wiring/pin-map.md)
- [Design](../docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md)

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
