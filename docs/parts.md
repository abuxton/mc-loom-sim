# Parts list

What's on the bench, what each day adds, and what's still in the box. It grows a day at a time, like the loom.

- [On the bench so far](#on-the-bench-so-far)
- [What each day adds](#what-each-day-adds)
- [Still to come](#still-to-come)
- [Appendix A: what I bought](#appendix-a-what-i-bought)
- [Appendix B: everything in the ELEGOO kit](#appendix-b-everything-in-the-elegoo-kit)
- [Adding a part](#adding-a-part)

The pictures are drawings, for telling one part from another. They aren't to scale, and yours may look a bit different.

## On the bench so far

This is everything in use by the end of Day 5.

| Picture | Part | How many | First used | What it plays |
|---|---|---|---|---|
| <img src="parts/mega.svg" width="180" alt="A blue Mega 2560 board with a USB socket and rows of pin sockets"> | **ELEGOO Mega 2560 R3** | 1 | Day 1 | the mo.unit |
| <img src="parts/usb-cable.svg" width="180" alt="A blue cable with a flat USB-A plug and a square USB-B plug"> | **USB A-to-B cable** | 1 | Day 1 | power for the Mega, and the way in from the Mac |
| <img src="parts/breakout.svg" width="180" alt="A black board covered in labelled screw terminals"> | **GeeekPi terminal breakout** | 1 | Day 2 | the mo.unit's terminal blocks |
| <img src="parts/power-module.svg" width="110" alt="A small black board with a barrel socket, a USB socket and two yellow jumpers"> | **MB102 power module** | 1 | Day 2 | the battery |
| <img src="parts/adaptor.svg" width="180" alt="A black mains plug with a lead and a round barrel plug"> | **9V 1A adaptor** | 1 | Day 2 | feeds the power module |
| <img src="parts/breadboard.svg" width="180" alt="A long white breadboard with 63 columns of holes"> | **Full-size breadboard** | 1 | Day 2 | the bench |
| <img src="parts/breadboard-half.svg" width="150" alt="A short white breadboard with 30 columns of holes"> | **Half-size breadboard** | 2 | Day 4 | the handlebars, then the lamps |
| <img src="parts/buttons.svg" width="180" alt="Five square push buttons with yellow, blue, black, green and red caps"> | **Push button, four legs** | 6 | Day 2 | AUX2, then left, right, light, start and horn |
| <img src="parts/leds.svg" width="180" alt="Red, yellow, green, blue and white LEDs, each with one long leg and one short"> | **LED** | 8 | Day 2 | the bulbs and tell-tales |
| <img src="parts/resistor-220.svg" width="180" alt="A blue resistor with red, red, black, black and brown stripes"> | **220 Ω resistor**: red, red, black, black, brown | 8 | Day 2 | one for each LED |
| <img src="parts/resistor-10k.svg" width="180" alt="A blue resistor with brown, black, black, red and brown stripes"> | **10 kΩ resistor**: brown, black, black, red, brown | 1 | Day 3 | holds the lock wire LOW with the key off |
| <img src="parts/key-switch.svg" width="110" alt="A round metal key switch"> | **Key switch** | 1 | Day 3 | the ignition lock |
| <img src="parts/relay-board.svg" width="180" alt="A blue board with eight blue relays and a row of screw terminals"> | **8-channel relay board** | 1 | Day 3 | the bike's relays: ignition, left and right so far |
| <img src="parts/jumpers-male.svg" width="180" alt="Coloured wires with a metal pin at both ends"> | **Male-to-male jumper wires** | a bundle | Day 2 | the loom |
| <img src="parts/jumpers-female.svg" width="180" alt="Coloured wires with a socket at one end and a metal pin at the other"> | **Female-to-male jumper wires** | 6 | Day 3 | the relay board's pins |

### The one that isn't a 10k

<img src="parts/resistor-10.svg" width="180" alt="A blue resistor with brown, black, black, gold and brown stripes">

This is a **10 Ω** resistor: brown, black, black, **gold**, brown. It's nearly the same to look at as the 10 kΩ, which has red where this has gold. I fitted one by mistake on Day 3, and on [Day 4](../day04/README.md#things-that-tripped-me-up) it smoked.

### Wire colours

- **Red:** power only, 3.3V or 5V
- **Black:** earth only
- **Yellow:** left
- **White:** right
- **Green:** light
- **Grey:** start
- **Orange:** horn

## What each day adds

Only the new parts are listed. Everything from the days before stays wired up.

### Day 1: Setup

- 1 × Mega 2560
- 1 × USB A-to-B cable

### Day 2: Bench, power and earth

- 1 × GeeekPi terminal breakout
- 1 × MB102 power module
- 1 × 9V 1A adaptor
- 1 × full-size breadboard
- 2 × LED, any colour: battery lamp and AUX2 lamp
- 2 × 220 Ω resistor
- 1 × push button: AUX2
- a handful of male-to-male jumper wires

### Day 3: Ignition lock and relays

- 1 × 8-channel relay board
- 1 × key switch
- 1 × LED, any colour: ignition lamp
- 1 × 220 Ω resistor
- 1 × 10 kΩ resistor
- 4 × female-to-male jumper wires
- about 6 × male-to-male jumper wires

### Day 4: Handlebar controls

- 5 × push button: left, right, light, start and horn
- 1 × half-size breadboard: the handlebars
- 11 × male-to-male jumper wires

### Day 5: Indicators and hazards

- 1 × green LED: indicator tell-tale
- 4 × yellow LED: front and rear indicators
- 5 × 220 Ω resistor
- 1 × half-size breadboard: the lamps
- 9 × male-to-male jumper wires
- 2 × female-to-male jumper wires
- cable ties, and a few more female-to-male jumper wires to make short ones longer: optional, but the boards sit better

## Still to come

These come from the [open issues](https://github.com/abuxton/mc-loom-sim/issues/19) and the [design](superpowers/specs/2026-12-08-mc-loom-sim-design.md), so they may change. Each day's exact list goes in above when it's written.

### Days 6 to 14

| Picture | Part | How many | Day | What it plays |
|---|---|---|---|---|
| <img src="parts/leds.svg" width="180" alt="Red, yellow, green, blue and white LEDs, each with one long leg and one short"> | **LEDs** | 2 white, 1 blue, 3 red | [6](https://github.com/abuxton/mc-loom-sim/issues/10), [7](https://github.com/abuxton/mc-loom-sim/issues/11) and [10](https://github.com/abuxton/mc-loom-sim/issues/14) | low and high beam, high-beam tell-tale, rear light, brake light, fault tell-tale |
| <img src="parts/buttons.svg" width="180" alt="Five square push buttons with yellow, blue, black, green and red caps"> | **Push buttons** | 4 | [7](https://github.com/abuxton/mc-loom-sim/issues/11) and [8](https://github.com/abuxton/mc-loom-sim/issues/12) | front brake, rear brake, kill switch, side stand |
| <img src="parts/buzzer.svg" width="150" alt="A round black buzzer with a white sticker that says remove seal"> | **Active buzzer** | 1 | [7](https://github.com/abuxton/mc-loom-sim/issues/11) | the horn |
| <img src="parts/motor.svg" width="180" alt="A small metal motor with red and black wires and a three-bladed fan"> | **DC motor and fan blade** | 1 | [8](https://github.com/abuxton/mc-loom-sim/issues/12) | the starter |
| <img src="parts/diode.svg" width="180" alt="A small black cylinder with a silver stripe at one end"> | **1N4007 diode** | 1 | [8](https://github.com/abuxton/mc-loom-sim/issues/12) | soaks up the kick when the motor stops |
| <img src="parts/lcd.svg" width="180" alt="A green board with a blue two-line display"> | **LCD1602 display** | 1 | [9](https://github.com/abuxton/mc-loom-sim/issues/13) | the dash |
| <img src="parts/potentiometer.svg" width="150" alt="A round black knob with three legs"> | **10 kΩ potentiometer** | 1 | [9](https://github.com/abuxton/mc-loom-sim/issues/13) | sets the display's contrast |
| <img src="parts/pn532.svg" width="180" alt="A red board with a square aerial track and two small switches"> | **PN532 NFC and RFID board** | 1 | [12](https://github.com/abuxton/mc-loom-sim/issues/16) | the RFID key |
| <img src="parts/imu.svg" width="150" alt="A small blue board with one chip and eight pins"> | **GY-521 motion sensor** | 1 | [13](https://github.com/abuxton/mc-loom-sim/issues/17), optional | the alarm's tilt sensor |

Two more things aren't settled yet:

- **Day 10:** six sense resistors, one for each lamp circuit it checks. The values get picked when we reach [the issue](https://github.com/abuxton/mc-loom-sim/issues/14).
- **Day 12:** a tag or card to be the key. The kit's RC522 reader is pictured with one of each.

Days [11](https://github.com/abuxton/mc-loom-sim/issues/15) and [14](https://github.com/abuxton/mc-loom-sim/issues/18) don't list any new parts.

### Extensions

These are for after Day 14. The boards run at 3.3V and the Mega's signals are 5V, which is what the two resistors are for.

| Picture | Part | How many | Extension | What it's for |
|---|---|---|---|---|
| <img src="parts/nano-esp32.svg" width="180" alt="A narrow teal board with a USB-C socket and a silver radio module"> | **Arduino Nano ESP32** | 1 | [A](https://github.com/abuxton/mc-loom-sim/issues/21), [D](https://github.com/abuxton/mc-loom-sim/issues/24), [E](https://github.com/abuxton/mc-loom-sim/issues/25) | a second module on the bus, a phone key, and the wireless link |
| <img src="parts/round-dash.svg" width="150" alt="A round screen in a dark metal case, showing a dial"> | **Waveshare round touch display** | 1 | [B](https://github.com/abuxton/mc-loom-sim/issues/22), [C](https://github.com/abuxton/mc-loom-sim/issues/23), [E](https://github.com/abuxton/mc-loom-sim/issues/25) | a round dash, and a tip-over sensor |
| <img src="parts/resistor-1k.svg" width="180" alt="A blue resistor with brown, black, black, brown and brown stripes"> | **1 kΩ resistor**: brown, black, black, brown, brown | 2 | [A](https://github.com/abuxton/mc-loom-sim/issues/21), [B](https://github.com/abuxton/mc-loom-sim/issues/22) | top half of the divider, one for each board |
| <img src="parts/resistor-2k.svg" width="180" alt="A blue resistor with red, black, black, brown and brown stripes"> | **2 kΩ resistor**: red, black, black, brown, brown | 2 | [A](https://github.com/abuxton/mc-loom-sim/issues/21), [B](https://github.com/abuxton/mc-loom-sim/issues/22) | bottom half of the divider, one for each board |
| <img src="parts/pigtail.svg" width="180" alt="A small white six-pin plug with six coloured wires ending in bare metal"> | **SH1.0 6-pin pigtail cable** | 1 | [B](https://github.com/abuxton/mc-loom-sim/issues/22) | the round display's tiny connector |
| <img src="parts/level-shifter.svg" width="150" alt="A small blue board with a row of pads for 3.3V and a row for 5V"> | **BSS138 4-channel level shifter** | 1, optional | [A](https://github.com/abuxton/mc-loom-sim/issues/21) | another way to join 5V and 3.3V. The resistors do the job without it |

### The wish list

I'm being good. For now.

| Picture | Part | How many | When | What it plays |
|---|---|---|---|---|
| <img src="parts/head-unit.svg" width="180" alt="Toy motorcycle handlebars with two dials and a round headlight, sawn off below"> | **Cockpit off a [12V ride-on motorcycle](https://www.costway.co.uk/12v-electric-battery-powered-ride-on-motorcycle-with-training-wheels-black.html)**, preferably a broken one | 1 | after Day 8, if temptation wins | the handlebars I don't have |
| <img src="parts/duck.svg" width="150" alt="A yellow rubber duck"> | **Rubber duck** | 1 | Day 11, fault-finding | sits on the handlebars I don't have. Senior diagnostics |

- The toy runs at 12V. **None of that goes near a Mega pin.** Cut its own wiring off the switches first.
- The duck needs no resistor and can't go in backwards.
- Claude's my duck already, so the rubber one would only be a proxy.

**Keep an eye on the 220 Ω resistors.** Eight are in use, and every new LED wants another. The kit has 120 resistors, but its packing list doesn't say how many of each, so count yours before Day 6.

## Appendix A: what I bought

### To start with

- **ELEGOO Mega 2560 R3 "Most Complete Ultimate Starter Kit"**: most of what's here. [Appendix B](#appendix-b-everything-in-the-elegoo-kit) has the lot.
- **GeeekPi Mega 2560 terminal-block breakout**
- **Gebildet 12 mm metal key switch**: on/off, stays where you turn it, already has wires on
- **ELEGOO 8-channel 5V relay module**
- **Aideepen PN532 NFC/RFID module V3**: a pack of two, so one's a spare
- **Jumper wires**: male-to-male, male-to-female and female-to-female
- **LEDs with wires already on**: not used yet
- **Waveshare ESP32-S3-Touch-LCD-1.28**: the round display, in a metal case, for the extensions
- **Arduino Nano ESP32 (ABX00083)**: for the extensions

### Bought or borrowed since

- **A box of push buttons with coloured caps**, from Amazon, for Day 4. The kit's five were missing.
- **Two half-size breadboards**, borrowed from the Pi Hut's Let it Glow calendar. The handlebars have one, and the lamps can have the other.
- **One push button**, borrowed from the same calendar for Day 2. It's been swapped for one of the new ones since.

### Tools

There's a separate shopping list for tools, a multimeter first, in [issue 28](https://github.com/abuxton/mc-loom-sim/issues/28).

## Appendix B: everything in the ELEGOO kit

This is the packing list from the kit's own manual (V1.0.2021.05.13), with what the loom uses each part for. It's what should be in the box. Mine was missing its five buttons, or "buttoms" as the lid has it.

### Boards and power

- 1 × Mega 2560 controller board: **Day 1**
- 1 × USB cable: **Day 1**
- 1 × power supply module (MB102): **Day 2**
- 1 × 9V 1A adaptor: **Day 2**
- 1 × 830-hole breadboard: **Day 2**
- 1 × prototype expansion module: not used
- 1 × 9V battery with a snap-on clip: not used

### Wires

- 65 × breadboard jumper wire, male-to-male: **Day 2 on**
- 20 × female-to-male Dupont wire: **Day 3 on**

### LEDs

- 5 × red: **Days 6, 7 and 10**
- 5 × yellow: **Day 5**
- 5 × green: **Day 5**
- 5 × blue: **Day 6**
- 5 × white: **Day 6**
- 2 × RGB: not used

### Small components

- 120 × resistor, mixed values: **Day 2 on**
- 5 × button: **Days 2 and 4**, if you got them
- 5 × diode rectifier (1N4007): **Day 8**
- 2 × 10 kΩ potentiometer: **Day 9**
- 5 × ceramic capacitor marked 104: not used. The manual says 104 pF, but that marking means 100 nF
- 5 × 22 pF ceramic capacitor: not used
- 2 × 100 µF electrolytic capacitor: not used
- 2 × 10 µF electrolytic capacitor: not used
- 5 × NPN transistor PN2222: not used
- 5 × NPN transistor S8050: not used
- 2 × photoresistor: not used
- 1 × thermistor: not used
- 1 × tilt ball switch: not used
- 1 × L293D motor driver chip: not used
- 1 × 74HC595 shift register chip: not used

### Sound, movement and switching

- 1 × active buzzer: **Day 7**
- 1 × passive buzzer: not used. It looks much like the active one, which has the sticker on
- 1 × fan blade and 3–6V motor: **Day 8**
- 1 × 5V relay: not used, as the relay board does this job
- 1 × servo motor SG90: not used
- 1 × stepper motor: not used
- 1 × ULN2003 stepper motor driver: not used

### Displays

- 1 × LCD1602 module, with pins fitted: **Day 9**
- 1 × MAX7219 dot-matrix module: not used
- 1 × one-digit 7-segment display: not used
- 1 × four-digit 7-segment display: not used

### Sensors and modules

- 1 × GY-521 motion sensor: **Day 13**, optional
- 1 × RC522 RFID module: a spare way to do **Day 12**
- 1 × DS1307 clock module: not used
- 1 × ultrasonic sensor: not used
- 1 × HC-SR501 PIR motion sensor: not used
- 1 × sound sensor: not used
- 1 × water level sensor: not used
- 1 × DHT11 temperature and humidity sensor: not used

### Controls

- 1 × rotary encoder: not used
- 1 × joystick: not used
- 1 × membrane keypad: not used
- 1 × infrared remote control: not used
- 1 × infrared receiver: not used

## Adding a part

When a day brings in something new:

1. Draw it in [`tools/parts.py`](../tools/parts.py) and add it to `PARTS`. If it's already in the wiring pictures, borrow that drawing so the two match.
2. Run `make wiring`.
3. Add it to **On the bench so far**, and take it out of **Still to come**.
4. List what's new under **What each day adds**.
5. If it was bought specially, add it to **Appendix A**.
6. Run `make test`. It checks that every picture is up to date and used on this page.

The Mega's picture is from [Wokwi's elements](https://github.com/wokwi/wokwi-elements), under the MIT licence. The rest are drawn for this project.
