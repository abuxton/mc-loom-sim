# Day 1 – Setup: from a box of bits to a blinking Mega

No wiring today. Day 1 is about:

- checking the box
- getting the tools installed
- making sure the Mac and the Mega can talk to each other

By the end the Mega is flashing at proper indicator speed and repeating back whatever I type at it, and the repo has its first tag.

```bash
./day01/teach.sh --dry-run    # read it all first
./day01/teach.sh              # then do it
```

## What's on the bench today

- The ELEGOO Mega 2560 and its USB A-to-B cable
- The rest of the kit, out of the box and checked
- The extras, checked but not fitted yet:
  - the GeeekPi breakout
  - the key switch
  - the 8-channel relay board
  - the two PN532 boards

### The kit check

The design assumes these are in the kit. Anything missing goes in `day01/NOTES.md`.

| Part | How many | What for |
|---|---|---|
| Push buttons | 10 or more | turn left, turn right, light, start, horn, kill, front brake, rear brake, side stand, AUX2 |
| Amber/yellow LEDs | 4 | indicators: front and rear on each side |
| White LEDs | 2 | low beam, high beam |
| Red LEDs | 3 | brake, rear light, fault tell-tale |
| Green LED | 1 | indicator tell-tale |
| Blue LED | 1 | high-beam tell-tale |
| Any LED | 1 | AUX2 ("heated grips") |
| Resistors, including a 10 kΩ | a bag | LED current limiting, the ignition pull-down |
| 1N4007 diode | 1 | across the starter motor |
| Active buzzer | 1 | the horn |
| DC motor | 1 | the starter |
| LCD1602 + potentiometer | 1 + 1 | the dash |
| MB102 breadboard power module | 1 | the "battery" |

Nothing on that list is a showstopper. If I'm short of a switch, the firmware can latch a button instead, and any input can be faked from the serial console.

## The theory, with a brew

**arduino-cli is the Arduino IDE without the IDE.** It compiles, uploads and runs the serial monitor from the terminal. That's what makes do-nothing lessons work: every step is a command the lesson can show you and, if you press `[r]`, run.

**A core is the compiler for a family of chips.** The Mega 2560 is an AVR chip, so it needs the `arduino:avr` core. The board itself is named by its FQBN, the fully qualified board name: `arduino:avr:mega:cpu=atmega2560`. [`lib/loom.sh`](../lib/loom.sh) remembers that, and finds the port, so an upload is just:

```bash
. lib/loom.sh && loom_upload day01/bench/flasher
```

**Apple Silicon needs Rosetta 2.** The AVR compiler in the Arduino core is still built for Intel Macs. On an M-series Mac every compile fails with `bad CPU type in executable` until Rosetta 2 is installed. The lesson checks for it and only installs it if it's missing.

**Ports.** The Mega's port has one of these names:

- `/dev/cu.usbmodem…`: a genuine Mega
- `cu.usbserial…` or `cu.wchusbserial…`: a clone with a CH340 USB chip
- `/dev/ttyACM…` or `/dev/ttyUSB…`: either kind, on Linux

`loom_port` looks for all of them. If there are two boards plugged in, it says so rather than guessing, and `export LOOM_PORT=/dev/…` picks one.

**Why the blink is 90 a minute.** UK lighting rules (and the UNECE regulations behind them) want indicators flashing at 90 per minute, give or take 30. So rather than the usual one-second Blink, `flasher` runs at 90: 333 ms on, 333 ms off. Day 5's indicators will use exactly this. *I still need to check that figure against RVLR 1989 and UNECE R6 before I lean on it.*

**millis(), not delay().** `delay()` stops the whole board. That's fine for a blink, but from Day 3 the Mega has a loom to keep an eye on, so even today's sketches use `millis()` and check whether it's time to do something.

**Wiring diagrams are text.** Each day's wiring is a little YAML file in [`docs/wiring/`](../docs/wiring/) listing only what that day adds. [WireViz](https://github.com/wireviz/WireViz), a free tool made for drawing cable harnesses, turns it into a diagram. `make wiring` stacks Day 1 up to today and colours today's new parts pale yellow, so over the series the loom grows from "Mega on USB" to the full harness, and `git diff` shows exactly what each day changed. It needs Graphviz from Homebrew, and WireViz goes in a `.venv` with `make venv`.

**Opening the serial port resets the Mega.** When the monitor connects, the USB chip toggles a line called DTR and the Mega restarts. That's why the hello banner turns up every time. From Day 3 a restart would lose the loom's state (ignition on, engine running), so the lessons keep one monitor open in a second terminal rather than reconnecting.

## Building it

Nothing to build yet. Plug the Mega in with the USB A-to-B cable: the green ON LED lights, and the orange L LED may already be blinking from the factory.

![Day 1 wiring: the Mac, the USB cable and the Mega](../docs/wiring/day01.svg)

That's the whole loom so far. It'll get busier.

## The code

| Sketch | What it does | New idea |
|---|---|---|
| [`bench/flasher`](bench/flasher/flasher.ino) | The L LED (D13) flashes at 90 a minute | timing with `millis()` |
| [`bench/hello`](bench/hello/hello.ino) | A banner, uptime every 5 s, it echoes what you type, and answers `status` | serial at 115200, reading a line into a fixed buffer |

The flasher in one line: if it's been 333 ms since the last change, flip the LED.

```cpp
if (now - lastToggle >= FLASH_HALF_PERIOD_MS) {
  lastToggle = now;
  lampOn = !lampOn;
  digitalWrite(LED_BUILTIN, lampOn ? HIGH : LOW);
}
```

Subtracting, rather than comparing with a time in the future, keeps it working when `millis()` wraps round after 49 days. I'm not planning to leave it on that long, but it's a good habit.

`hello` reads characters into a 64-character buffer until it sees Enter, then prints `you said: …`. Anything longer is cut short rather than running off the end of the buffer. It doesn't use Arduino's `String` class, because on a board with 8 KB of RAM a fixed buffer is the safer habit.

## Try it without the bench

Run `make sim`, then open one of these from `tmp/sim/` in [Velxio](https://velxio.dev), a simulator that runs in the browser. [How to open it](../README.md#virtual-benches) is in the main README.

| File | What's on the Mega |
|---|---|
| `day01-flasher.zip` | the 90-a-minute blink |
| `day01-hello.zip` | the one that talks back |

There's only the Mega, because that's all there is today. The Mac setup can't be simulated, so the kit check, `arduino-cli` and the port are still yours to do.

## Things that tripped me up

_To fill in after doing the day._

## What's next

Day 2 is the bench:

- The breakout goes on.
- The MB102 power module comes out.
- We make a "battery" rail and an "earth" rail.

That's also where we find out why eight relays can't all run off the Mac's USB port.

## References

- [arduino-cli: getting started](https://arduino.github.io/arduino-cli/latest/getting-started/)
- [Arduino Mega 2560 Rev3](https://docs.arduino.cc/hardware/mega-2560/)
- [Apple: if you need to install Rosetta on your Mac](https://support.apple.com/en-gb/102527)
- [motogadget mo.unit manual](https://manuals.motogadget.com/mo-unit/en/)
- [Pin map](../docs/wiring/pin-map.md)
- [WireViz](https://github.com/wireviz/WireViz)

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
