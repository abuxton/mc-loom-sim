# mc-loom-sim: a motorcycle wiring loom on the desk

[![License](https://img.shields.io/github/license/abuxton/mc-loom-sim)](https://github.com/abuxton/mc-loom-sim/blob/main/LICENSE)
[![Open Issues](https://img.shields.io/github/issues/abuxton/mc-loom-sim)](https://github.com/abuxton/mc-loom-sim/issues)
[![Last Commit](https://img.shields.io/github/last-commit/abuxton/mc-loom-sim)](https://github.com/abuxton/mc-loom-sim/commits/main)
[![Board: Arduino Mega 2560](https://img.shields.io/badge/board-Arduino_Mega_2560-00979D?logo=arduino&logoColor=white)](https://docs.arduino.cc/hardware/mega-2560/)
[![Diagrams: WireViz](https://img.shields.io/badge/diagrams-WireViz-FFFFAA)](https://github.com/wireviz/WireViz)

I've wanted to properly understand bike electrics for a while. Not "follow the colours on the diagram" understand, but know why the indicators sit on a permanent feed, what the ignition relay is really switching, and where to start when something stops working. The grown-up answer is a [motogadget mo.unit](https://manuals.motogadget.com/mo-unit/en/): a little box that replaces a custom bike's fuses, relays and flasher, runs the whole loom from push buttons, and costs more than I'd like to spend on something I'm going to poke at on the kitchen table.

So this is the cheap version. An Arduino Mega plays the part of the mo.unit, LEDs stand in for the bulbs, a buzzer is the horn, and a little motor is the starter. I'm building it a day at a time, the same way I did the [Pi Hut advent calendar](https://github.com/abuxton/pihut-advent), with a do-nothing script for each day that explains every step and runs nothing unless I say so. The end goal is a rig I can break on purpose and practise fault finding on.

> **This is a teaching model.** Everything runs at 5V on the desk. It isn't a wiring guide for a real motorcycle, and nothing here is road-legal advice. Where it follows UK lighting rules, that's so the model behaves like a real bike, not a promise that it's right for yours.

**Read it as a website:** [mc-loom-sim, a day at a time](https://abuxton.github.io/mc-loom-sim/), with each lesson step by step beside a simulated Mega you can run the sketches on, faults and all. [`web/`](web/README.md) says how it's made.

## The hardware

| Part | What it plays |
|---|---|
| ELEGOO Mega 2560 R3 "Most Complete Ultimate Starter Kit" | The Mega is the mo.unit. From the kit: buttons for the handlebar switches, LEDs for bulbs, the buzzer for the horn, a DC motor for the starter, an LCD for the dash, and the breadboard power module for the "battery" |
| GeeekPi Mega 2560 terminal-block breakout | Screw terminals on every pin, standing in for the mo.unit's terminal blocks |
| Gebildet 12mm key switch | The ignition lock |
| ELEGOO 8-channel 5V relay module | The eight switched circuits: ignition, starter, low beam, high beam, left and right indicators, brake, horn |
| Aideepen PN532 NFC/RFID module (×2) | An RFID key, swapped in for the key switch later on |
| Jumper wires and pre-wired LEDs | The loom itself |
| Waveshare ESP32-S3 1.28" round touch LCD *(extensions)* | A round TFT dash, and a tip-over sensor from its motion sensor |
| Arduino Nano ESP32 *(extensions)* | A second module on the bike's "bus", and a phone proximity key |

There's a picture of every part, and which day needs it, in the [parts list](docs/parts.md). Every pin is listed in the [pin map](docs/wiring/pin-map.md).

## Wiring diagrams

The wiring is drawn with [WireViz](https://github.com/wireviz/WireViz) from text. Each `docs/wiring/dayNN.yaml` holds only what that day adds, and `make wiring` draws `dayNN.svg`/`.png` showing everything from Day 1 to that day, with the day's new parts highlighted. So the diagrams show the loom growing one day at a time.

```bash
make venv      # once: WireViz into .venv (needs Graphviz: brew install graphviz)
make wiring    # redraw every day
```

| Day | Diagram |
|---|---|
| 1 | [Mega on USB](docs/wiring/day01.svg) |
| 2 | [Battery, earth, first button and lamp](docs/wiring/day02.svg) |
| 3 | [Key, relay board and the ignition rail](docs/wiring/day03.svg) |
| 4 | [Handlebar buttons](docs/wiring/day04.svg) |
| 5 | [Indicators, hazards and the lamp board](docs/wiring/day05.svg) |

## Virtual benches

Days 1 to 5 can be tried in a browser, with no parts, using [Velxio](https://velxio.dev). Each `dayNN/sim/diagram.json` is that day's whole bench, made from the same lists that draw the breadboard pictures.

```bash
make sim    # writes the circuits, and a .zip for each sketch in tmp/sim/
```

Then, in Velxio's editor:

1. Click the open icon above the file tree and choose a `.zip` from `tmp/sim/`.
2. Press Run. It compiles the sketch first.
3. Open the serial monitor at 115200.

Velxio gives you [three compiles before it asks you to sign in](https://velxio.dev/docs/getting-started/plans/). A free account is enough.

Some parts are stand-ins: AA batteries for the power module, a slide switch for the key, and a relay board built from bits. Each day's README says what's different.

## The days

| Day | Topic |
|---|---|
| [1](day01/README.md) | Setup: from a box of bits to a blinking Mega |
| [2](day02/README.md) | Bench, power and earth |
| [3](day03/README.md) | Controller skeleton, ignition lock, relays |
| [4](day04/README.md) | Handlebar controls |
| [5](day05/README.md) | Indicators and hazards |
| 6 | Lights |
| 7 | Brake and horn |
| 8 | Starter, stand and kill |
| 9 | LCD dashboard |
| 10 | Fuses and lamp-out detection |
| 11 | Fault-finding practice |
| 12 | RFID key |
| 13 | Alarm (optional) |
| 14 | Horn-button setup menu (optional) |

The order after Day 4 may shuffle a bit, depending on what the bench teaches me. The plan for each day is tracked in the [issues](https://github.com/abuxton/mc-loom-sim/issues).

### Extensions (optional, after Day 14)

Two ESP32 boards join as extra modules alongside the Mega. They run at 3.3V, so every link to the 5V Mega is level-shifted. The details are in the [design, §8a](docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md#8a-extensions-optional-after-day-14).

| Ext | Topic |
|---|---|
| A | Talking between modules: 5V vs 3.3V, a serial "bus", link loss |
| B | Round TFT dash |
| C | Tip-over sensor |
| D | Phone proximity key |
| E | Wireless dash (stretch) |

## How to follow along

Each day's folder has a `README.md` and a `teach.sh` lesson. The lesson is a do-nothing script: every step explains itself and shows the exact command, and **nothing runs unless you choose it**.

```bash
./day01/teach.sh --help       # what the lesson covers, modes, keys
./day01/teach.sh --list       # the steps, in order
./day01/teach.sh --dry-run    # read it all, run nothing
./day01/teach.sh              # step by step: [r]un / [m]anual / [s]kip / [q]uit
./day01/teach.sh --from 5     # resume at step 5
```

The lesson framework is [`lib/do-nothing.sh`](lib/do-nothing.sh), copied from the [do-nothing scripting template](https://github.com/abuxton/do-nothing-scripting-template), which grew out of pihut-advent. It runs on macOS's built-in bash 3.2. The Arduino helpers (finding the board, compiling, uploading) are in [`lib/loom.sh`](lib/loom.sh). The shell scripts have tests:

```bash
make test    # the shell and Python tests, and the controller's logic
make lint    # shellcheck
```

### On an iPad

Use an iPad for reading, and a computer for doing. Each day's guide, such as [Day 1](day01/README.md), and the diagrams in [`docs/wiring/`](docs/wiring/) open in Safari. In [iSH](https://ish.app), a small Alpine Linux, you can also do a dry run of a lesson, which prints every step and runs nothing:

```bash
apk add bash git less
git clone https://github.com/abuxton/mc-loom-sim && cd mc-loom-sim
./day01/teach.sh --dry-run | less -R
```

Stick to the dry run there. These lessons were built for a computer: they use tools iSH's packages don't cover, and it can't see USB devices. A lesson that runs for real on an iPad has to be built for one from the start.

## References

- [motogadget mo.unit blue / basic manual](https://manuals.motogadget.com/mo-unit/en/): the real thing this models
- [arduino-cli docs](https://arduino.github.io/arduino-cli/)
- [Dan Slimmon: Do-nothing scripting](https://blog.danslimmon.com/2019/07/15/do-nothing-scripting-the-key-to-gradual-automation/)
- [abuxton/pihut-advent](https://github.com/abuxton/pihut-advent): where the lesson format came from
- [Design](docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md): how it should behave, and why

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
