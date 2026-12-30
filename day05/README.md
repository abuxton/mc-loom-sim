# Day 5 – Indicators and hazards: a flasher that never stops to wait

Today the left and right buttons get their proper jobs. A tap's a lane change, a press cancels itself, and both together are the hazards, which carry on with the key off. There are lamps at the front and back, two more relays ticking, and a green light on the dash.

```bash
./day05/teach.sh --dry-run    # read it all first
./day05/teach.sh              # then do it
```

Steps 1 to 18 only need one LED, one resistor and one wire. If that's enough for one sitting, carry on later with `./day05/teach.sh --from 19`.

## What's on the bench today

| Part | How many | What it plays |
|---|---|---|
| Day 4's bench, still wired | 1 | battery, earth, ignition and the handlebars |
| Green LED | 1 | the indicator tell-tale on the dash |
| Yellow LED | 4 | the amber indicators, front and rear |
| 220 Ω resistor (red, red, black, black, brown) | 5 | one per LED |
| Half-size breadboard | 1 | the lamps |
| Male-to-male jumper wires | 9 | 1 for the tell-tale, then 2 each of red, black, yellow and white |
| Male-to-female jumper wires | 2 | the relay signals, yellow and white |

The kit has five yellow LEDs. If one's your battery lamp, that leaves exactly four.

Read the fourth stripe on every resistor. Black's what you want. Gold or silver is the wrong one, and [Day 4](../day04/README.md#things-that-tripped-me-up) has what happens next.

## The theory, with a brew

**The indicators don't need the key.** The ignition rail from Day 3 dies when you turn the key off, and hazards have to work on a bike that's switched off at the side of the road. So relays 5 and 6 are fed straight from the battery rail. The wiring would let you indicate with the key off. It's the controller that says no.

**How fast is a flasher?** The [Road Vehicles Lighting Regulations 1989](https://www.legislation.gov.uk/uksi/1989/1796/schedule/7/made) want between 60 and 120 flashes a minute, and some way for the rider to tell they're on. Ours does 90, on for a third of a second and off for a third, and there's one green tell-tale for both sides. This is a teaching model, so that's to make it behave like a real bike, not a promise it's legal.

**Never stop to wait.** The easy way to flash a lamp is on, `delay()`, off, `delay()`. But `delay()` stops the whole Mega, and it can't see a button until it's finished. The other way is to look at the clock every time round and ask which half of the flash we're in. Same flash, and nothing gets missed.

**What your thumb means:**

| Do this | What it does |
|---|---|
| tap, under 250 ms | lane change: three flashes |
| press, up to 1 second | on, and cancels itself after 20 seconds |
| hold, 1 second or more | on until you turn it off |
| same side again | off |
| other side | swaps over |
| both together for 2 seconds | hazards, or hazards off |

That's how the [mo.unit's manual](https://manuals.motogadget.com/mo-unit/en/) has it, apart from the last bit. It doesn't say how you turn the hazards off, so that one's our choice. So is needing the key to start them. You don't need it to stop them.

## Building it

Everything unplugged before any wiring. The faded wires in each picture are the ones already fitted. Red's for power, black's for earth, everything on the left is yellow and everything on the right is white.

### The tell-tale (step 8)

On the main board, between the AUX2 button and the AUX2 lamp.

| | From | To |
|---|---|---|
| 1 | Mega D7 | a48 |
| 2 | Green LED long leg in e48 | short leg in e46 |
| 3 | 220 Ω resistor, b46 | top EARTH `-` rail |

![A green LED between the AUX2 button and the AUX2 lamp on the main board, with a wire from the breakout's terminal 7](../docs/wiring/day05-step08.svg)

That's all you need for the first half.

### Relays 5 and 6 (step 20)

| | From | To | Colour |
|---|---|---|---|
| 1 | Mega D44 | IN5 | yellow, left |
| 2 | Mega D45 | IN6 | white, right |
| 3 | BATT `+` rail | K5's middle screw, COM | red |
| 4 | BATT `+` rail | K6's middle screw, COM | red |

BATT is the top `+` rail, the one the battery lamp's on. The bottom one's IGN, and it dies with the key.

![Two signal wires from the breakout's terminals 44 and 45 to IN5 and IN6, and two red wires from the battery rail to the middle screws of relays 5 and 6](../docs/wiring/day05-step20.svg)

### Earth the lamp board (step 21)

Same way round as the others: row a at the top, column 30 on the left.

| | From | To |
|---|---|---|
| 1 | main board, bottom EARTH `-` rail | lamp board, top `-` rail |
| 2 | lamp board, top `-` rail | lamp board, bottom `-` rail |

![A half-size breadboard beside the relay board, with one black wire from the main board's earth rail and another joining its own two minus rails](../docs/wiring/day05-step21.svg)

### The four lamps (step 22)

Front lamps in the top half, rear in the bottom, left on the left.

| | Lamp | Long leg | Short leg | Resistor |
|---|---|---|---|---|
| 1 | FRONT LEFT | e29 | e27 | a27 to the top `-` rail |
| 2 | FRONT RIGHT | e11 | e9 | a9 to the top `-` rail |
| 3 | REAR LEFT | h29 | h27 | j27 to the bottom `-` rail |
| 4 | REAR RIGHT | h11 | h9 | j9 to the bottom `-` rail |

Then the wires that run from the front of the bike to the back:

| | From | To | Colour |
|---|---|---|---|
| 5 | b29 | f29 | yellow, left |
| 6 | b11 | f11 | white, right |

![Four amber LEDs on the lamp board, front pair in the top half and rear pair in the bottom, each with its own resistor to earth](../docs/wiring/day05-step22.svg)

The gap in the middle's for the headlamp, rear light and brake light.

### Feed the lamps (step 23)

| | From | To | Colour |
|---|---|---|---|
| 1 | K5's right-hand screw, NO | a29 | yellow, left |
| 2 | K6's right-hand screw, NO | a11 | white, right |

![A yellow wire from relay 5 to the front left lamp and a white wire from relay 6 to the front right lamp](../docs/wiring/day05-step23.svg)

When you power up, the lamps should stay dark until you ask for them. If they don't, they're in NC, or straight on a `+` rail.

The same thing as a [WireViz diagram](../docs/wiring/day05.svg), if you prefer boxes and lines.

## The code

| Sketch | What it does | New idea |
|---|---|---|
| [`bench/flasher`](bench/flasher/flasher.ino) | Flashes the tell-tale two ways, and counts how many taps each one notices | `delay()` against `millis()` |
| [`firmware/loom`](../firmware/loom/loom.ino) | The controller, now with indicators and hazards | a flasher that never waits |

**Only one of them's on the Mega at a time.** While `flasher` is on there the key's dead, and so are AUX2 and four of the handlebar buttons. They come back when the controller goes on at step 17.

This is the whole flasher:

```cpp
return turn_ != Turn::Off && (now - startedAt_) % FLASH_MS < FLASH_ON_MS;
```

How long since it started, and is that in the lit half or the dark half? It gets asked thousands of times a second and never waits for anything.

**It lights the moment you press.** It can't know yet if that's a tap or a hold, so it starts flashing and decides how long for when you let go. Waiting to find out would make it feel slow.

**The relays and the tell-tale get the same answer**, so they can't drift apart.

**It remembers.** `set cancel` saves to the Mega's EEPROM, which survives being unplugged. New on the console:

| Command | What it does |
|---|---|
| `set cancel 10` | seconds until a press cancels itself: `off`, `10`, `20` or `30` |
| `get` | shows the setting |
| `status` | now has `TURNL=`, `TURNR=` and a `turn` line that says what they're doing and how long's left |

With `set cancel off`, a tap stays on like a press does. That's the mo.unit's rule too: no countdown, no lane change.

![Indicating left: relay 5 on, both left lamps lit and the green tell-tale lit with them](../docs/wiring/day05-step25.svg)

![Hazards with the key off: the ignition rail is dead, and all four lamps are lit through relays 5 and 6](../docs/wiring/day05-step27.svg)

## Breaking it on purpose

| Do this | What should happen | Why |
|---|---|---|
| Pull the lamp board's earth, hazards on | four dark lamps, relays still ticking, tell-tale still flashing | the lamps share one way home, and the controller can't tell |
| Pull the left front-to-rear wire, left on | rear left dead, everything else carries on | nothing checks that a lamp lit. That's Day 10 |

![The lamp board's earth wire pulled out: both relays are on and all four lamps are dark](../docs/wiring/day05-step28.svg)

![The yellow front-to-rear wire pulled out: the front left lamp is lit and the rear left is dark](../docs/wiring/day05-step29.svg)

## Try it without the bench

Run `make sim`, then open one of these from `tmp/sim/` in [Velxio](https://velxio.dev), a simulator that runs in the browser. [How to open it](../README.md#virtual-benches) is in the main README.

| File | What's on the Mega |
|---|---|
| `day05-flasher.zip` | `delay()` against `millis()` |
| `day05-loom.zip` | the controller, with indicators and hazards |

Slide the key across first. For the hazards you need two buttons down at once and there's only one mouse, so use the serial monitor. Type `press left`, then `press right`, wait two seconds, then `release left` and `release right`.

The relay board has three relays on it now, numbered 1, 5 and 6 like the real ones. The other five aren't wired to anything yet, so they're left out.

Both faults in the table above can be tried here.

## Things that tripped me up

**No green light at step 12.** Everything else worked, which was the clue. With the flasher sketch on, the key and the other buttons are meant to be dead. `status` answered with `state  IGN` and a full row of buttons, so the Mega was still running Day 4's controller and had never heard of a light on D7. The upload hadn't gone on. I did it again and it flashed.

So before you check the wiring, type `status` and see which sketch answers.

**I typed the answer.** The lesson said "Type status: state OFF", so I typed `state OFF`, and the monitor said `don't know 'state OFF'. Try help`. You only type `status`. The rest is what it says back, and the lesson's clearer about that now.

**The short wires pulled the boards about.** Pushing a male end into a female one makes a longer wire, and a tie round the bundle keeps it out of the way. Give each join a tug, because it's one more place to come loose.

## What's next

Day 6 is lights: low beam, high beam, a rear light and the blue one on the dash.

## References

- [Road Vehicles Lighting Regulations 1989, Schedule 7](https://www.legislation.gov.uk/uksi/1989/1796/schedule/7/made): direction indicators, as first made
- [motogadget mo.unit manual](https://manuals.motogadget.com/mo-unit/en/)
- [Arduino: `millis()`](https://docs.arduino.cc/language-reference/en/functions/time/millis/)
- [Arduino: EEPROM](https://docs.arduino.cc/learn/built-in-libraries/eeprom/)
- [Pin map](../docs/wiring/pin-map.md)
- [Design](../docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md)

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
