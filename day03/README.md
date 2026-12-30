# Day 3 – Ignition: the key and the first relay

Today the bike gets a key. Turn it, a relay clicks, and the rail that's been dead since Day 2 comes alive. It's also the first day of the proper firmware, the one that stays and grows a bit every day.

```bash
./day03/teach.sh --dry-run    # read it all first
./day03/teach.sh              # then do it
```

## What's on the bench today

| Part | How many | What it plays |
|---|---|---|
| Day 2's bench, still wired | 1 | battery, earth and the AUX2 circuit |
| 8-channel relay board | 1 | the bike's relays. Only the first one works today |
| Key switch | 1 | the ignition lock |
| LED, any colour | 1 | the ignition lamp |
| 220 Ω resistor (red, red, black, black, brown) | 1 | for the LED |
| 10 kΩ resistor (brown, black, black, red, brown) | 1 | holds the lock wire LOW with the key off. The strip says 10K, not 10 |
| Female-to-male jumper wires | 4 | the relay board's pins |
| Male-to-male jumper wires | about 6 | the rest |

## The theory, with a brew

**A little current bosses a big one.** A relay's a switch worked by an electromagnet. The key only has to work a coil, so it can be small and its wires can be thin. The heavy current goes from the battery, through the relay, to the load.

**NC, COM and NO.** Three screws per relay. COM is the one that moves. It rests on NC, and swings over to NO when the relay's on. We want the ignition dead with the key out, so it's COM and NO.

**The board has two halves.** VCC runs the signal half, which is only a tiny light inside each black chip. JD-VCC runs the coils, at 71.4 mA each. I said on Day 2 I was assuming these relays were the same type as the kit's. In ELEGOO's photo of the board they're marked SRD-05VDC-SL-C, which is the same one. Worth a glance at yours.

**So the jumper comes off.** The board arrives with VCC and JD-VCC joined, for running everything from one supply. We've got two. Leave the jumper on and the Mega's 5V is joined to the battery's 5V, and that's the thing Day 2 said never to do.

**LOW means on.** The inputs are active LOW. If a pin's LOW for even a moment at power-up, its relay clicks. Relay 2 is going to be the starter. So the firmware sets all eight pins HIGH before it does anything else.

**The lock's the odd one out.** The buttons on this loom switch to earth. The lock gets a positive from the key, same as on a mo.unit. With the key off, nothing's holding that wire anywhere, so a 10 kΩ resistor ties it to earth.

## Building it

Everything unplugged before every bit of wiring. The faded wires in each picture are the ones already fitted.

### Take the jumper off (step 9)

At the end of the relay board there are three pins: GND, VCC, JD-VCC. Pull the little jumper off VCC and JD-VCC, and keep it safe.

### The coil side (step 10)

Relay board screws-side up, towards the breadboard.

| | From | To |
|---|---|---|
| 1 | BATT `+` rail | JD-VCC, the pin at the very end |
| 2 | bottom EARTH `-` rail | GND, two pins along |

![The relay board below the breadboard, with a red wire from the BATT rail to JD-VCC and a black wire from the bottom EARTH rail to GND](../docs/wiring/day03-step10.svg)

### The signal side (step 11)

These go on the long row of ten pins.

| | From | To |
|---|---|---|
| 1 | Mega 5V | a63 |
| 2 | b63 | VCC, the last pin in the row |
| 3 | Mega D40 | IN1 |

![Three more wires: the Mega's 5V to column 63, column 63 to VCC, and D40 to IN1](../docs/wiring/day03-step11.svg)

The bare Mega's drawn so you can see the pins. With a breakout fitted, use the terminals with the same labels.

### The ignition feed (step 18)

| | From | To |
|---|---|---|
| 1 | BATT `+` rail | K1 COM, the middle screw |
| 2 | K1 NO, the right-hand screw | IGN `+` rail |
| 3 | IGN `+` rail | j34 |
| 4 | LED long leg in h34 | short leg in h32 |
| 5 | j32 | bottom EARTH `-` rail, through 220 Ω |

![The BATT rail wired to relay 1's COM, its NO wired to the IGN rail, and the ignition LED on that rail](../docs/wiring/day03-step18.svg)

The power module's bottom jumper stays on **OFF**. The relay's the only thing that feeds that rail.

### The key (step 21)

| | From | To |
|---|---|---|
| 1 | Mega D22 | a61 |
| 2 | one key wire | c63, the Mega's 5V |
| 3 | the other key wire | e61 |
| 4 | d61 | d57, through 10 kΩ |
| 5 | a57 | top EARTH `-` rail |

**Check the resistor's fourth stripe.** Red is 10 kΩ. Gold is 10 Ω, which looks nearly the same, and with the key on it'd try to pull half an amp from the Mega's 5V.

![The key switch on the left, wired to the Mega's 5V in column 63 and to D22 in column 61, with the 10k resistor from column 61 to earth](../docs/wiring/day03-step21.svg)

The same thing as a [WireViz diagram](../docs/wiring/day03.svg), if you prefer boxes and lines.

## The code

| Sketch | What it does | New idea |
|---|---|---|
| [`bench/relay_click`](bench/relay_click/relay_click.ino) | Relay 1 on for two seconds, off for two | active LOW, and HIGH before OUTPUT |
| [`firmware/loom`](../firmware/loom/loom.ino) | The controller: key on, relay on | one file per job |

```cpp
digitalWrite(RELAY_PINS[i], HIGH);
pinMode(RELAY_PINS[i], OUTPUT);
```

**That order matters.** The other way round, the pin's LOW for a moment and every relay clicks on.

**The deciding is kept away from the pins.** [`ignition.cpp`](../firmware/loom/src/ignition.cpp) gets told what the lock says and what time it is, and answers whether the bike's on. It's never heard of D22. So `make test` can check it on the Mac, and on Day 12 the key can become an RFID (radio-frequency identification) tag without it noticing.

The controller also answers typed commands:

| Command | What it says |
|---|---|
| `status` | the state, the lock input and the ignition relay |
| `version` | which day's firmware this is |
| `help` | the list |

Opening the serial monitor restarts the Mega. With the key on, the relay drops out and clicks back in.

![Key on: relay 1 has switched, the IGN rail is live, and both the battery lamp and the ignition LED are lit](../docs/wiring/day03-step26.svg)

The AUX2 button does nothing today. The controller learns about buttons on Day 4.

## Breaking it on purpose

| Do this | What should happen | Why |
|---|---|---|
| Pull the JD-VCC wire with the relay clicking | the little light carries on, the click stops | told to switch, but no power to do it |
| Pull K1's COM wire with the key on | ignition LED out, relay still clicking, `status` still says `IGN=1` | the relay's fine, there's nothing arriving for it to pass on |
| Pull the 10 kΩ resistor's earth with the key off | anything, or nothing | nobody's holding the pin LOW |

![The ignition feed pulled out: the relay is still on, but the IGN rail and its LED are dead](../docs/wiring/day03-step28.svg)

## Try it without the bench

Run `make sim`, then open one of these from `tmp/sim/` in [Velxio](https://velxio.dev), a simulator that runs in the browser. [How to open it](../README.md#virtual-benches) is in the main README.

| File | What's on the Mega |
|---|---|
| `day03-relay_click.zip` | relay 1 on for two seconds, off for two |
| `day03-loom.zip` | the controller, as it was at the end of Day 3 |

**The key's a slide switch**, and it starts off. Slide it across to turn the key.

**The relay board's made from parts**, because Velxio only has bare relays. A bare one wants 71 mA, far more than a Mega pin can give. So there's a second breadboard with a transistor to work the coil, and a little red light like the real board's:

| On the real board | On the virtual one |
|---|---|
| JD-VCC | top `+` rail |
| GND | top `-` rail |
| VCC | bottom `+` rail |
| IN1 | column 7, bottom half |

It works the same way: LOW means on. The real board has a chip that keeps the two halves apart with light, and this one doesn't.

The first two faults in the table above can be tried here: delete the red wire to that top `+` rail, or the one to the relay's COM. The third one's for the bench.

## Things that tripped me up

**K1's COM wire wasn't in the BATT rail.** I left it out at step 25, then had to go and find the bad connection, or the lack of one. It's the same fault the lesson has you make on purpose at step 28, so I got there early.

**The 10 kΩ resistor was a 10 Ω.** I didn't find out until Day 4, when it smoked. The strips are marked 10K and 10, and I'd used the wrong one.

It works now. So far it definitely looks like something out of the Gremlins' Christmas party.

## What's next

Day 4 is the handlebar controls: a row of buttons, and telling a tap from a press from a hold.

## References

- [ELEGOO's 8-channel relay board](https://wiki.elegoo.com/oshw-parts-&-accessories/8-CHANNEL): the photo the pictures follow, and the separate-supply wiring
- ELEGOO's Mega kit download: the *SRD-05VDC-SL-C Relay* datasheet
- [motogadget mo.unit manual](https://manuals.motogadget.com/mo-unit/en/)
- [Pin map](../docs/wiring/pin-map.md)
- [Wokwi elements](https://github.com/wokwi/wokwi-elements): the Mega in the pictures
- [Design](../docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md)

> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)
