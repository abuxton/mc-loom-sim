#!/usr/bin/env bash
# Day 3 – Ignition: the key and the first relay
#   ./day03/teach.sh --help      what's covered, modes, keys
#   ./day03/teach.sh --dry-run   read the whole lesson, run nothing
#   ./day03/teach.sh             do it, step by step
# shellcheck disable=SC2016  # cmd strings run later via bash -c, so $(...) must not expand here
LESSON="$(cd "$(dirname "$0")" && pwd)"
cd "$LESSON/.." || exit 1
# shellcheck source=lib/do-nothing.sh
. lib/do-nothing.sh
# shellcheck source=lib/loom.sh
. lib/loom.sh

DN_TITLE="Day 3 – Ignition: the key and the first relay"
DN_DESC="Wire up the relay board with its own supply for the coils, hear relay 1 click, and use it to feed the dead ignition rail. Then fit the key switch, upload the first proper firmware, and turn the bike on."
DN_DONE="🏍️  All steps finished."

dn_steps() {
  guide "https://github.com/abuxton/mc-loom-sim/blob/main/day03/README.md" "Open today's guide" \
"Today's README has the wiring tables and a picture for each wiring step. Keep it open beside the terminal. If the page isn't there yet, it's in day03/README.md."

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "A little current bosses a big one" \
"A relay is a switch worked by an electromagnet. A small current through the coil pulls a contact over, and the contact carries the big current.

On a bike, the key and the buttons only need thin wires and small switches, because they're only working coils. The heavy current goes from the battery, through the relay, to the load, and never goes near the key."

  explain "NC, COM and NO" \
"Each relay has three screws:

- COM: common, the one that moves
- NC: normally closed, joined to COM when the relay is OFF
- NO: normally open, joined to COM when the relay is ON

We want the ignition rail dead with the key out, so it's COM and NO all the way. NC stays empty.

There's a little switch symbol printed above each set. The slanted arm starts at COM and rests on NC."

  explain "The relay board has two halves" \
"- The signal half runs from VCC. It's the Mega's side: a few milliamps to light a tiny LED inside each black chip.
- The coil half runs from JD-VCC. It's the muscle: 71.4 mA for every relay that's on.

The black chips are optocouplers. The Mega's side shines a light and the coil side sees it.

The board comes with a little jumper joining VCC to JD-VCC, so one supply can run both halves. We've got two supplies, so that jumper has to come off."

  explain "LOW means on" \
"The board's inputs are active LOW: pull IN1 down to earth and relay 1 comes on. Leave it HIGH and it's off. Backwards, same as Day 2's button.

It matters at power-up. If the Mega's pin starts out LOW, even for a moment, the relay clicks on. On a bike that could be the starter. So the very first thing the firmware does is set every relay pin HIGH."

  # ── Part 2: get one relay clicking ─────────────────────────────────
  manual "Get the parts out" \
"You need:

- Day 2's bench, still wired
- The 8-channel relay board
- The key switch and its key
- LED: 1, any colour
- 220 ohm resistor: 1 (red, red, black, black, brown)
- 10k ohm resistor: 1 (brown, black, black, red, brown). The strip says 10K, not 10
- Female-to-male jumper wires: 4, for the relay board's pins
- Male-to-male jumper wires: about 6
- A small screwdriver, for the relay's screws

Female-to-male wires have a socket on one end. That end goes on the relay board."

  manual "Unplug everything" \
"- Mega off USB
- Power module off, and its adaptor out of the wall

Battery off before you touch the loom."

  manual "Check the breakout's pins" \
"If yours got bent on Day 2, like mine did:

- Straighten them gently, once
- Check none are touching each other
- Fit it evenly, a bit at a time

No breakout? Wire straight into the Mega's own sockets. The labels are the same, and so are the pictures."

  manual "Take the relay board's jumper off" \
"The important one. Do it before any wires go on.

- Find the three pins at the end: GND, VCC, JD-VCC
- Pull off the little jumper joining VCC to JD-VCC
- Keep it somewhere safe

Leave it on and it joins the Mega's 5V to the battery's 5V. That's the two supplies pushing against each other that Day 2 warned about."

  manual "Wire the coil side" \
"Put the relay board screws-side up, towards the breadboard.

- BATT + rail to JD-VCC, the pin at the very end
- Bottom EARTH - rail to GND, two pins along
- Leave the VCC pin between them empty
- Picture: open docs/wiring/day03-step10.svg

These two are at the end of the board, not in the long row of ten."

  manual "Wire the signal side" \
"These use the long row of ten pins.

- Mega 5V to a63
- b63 to VCC, the last pin in the row
- Mega D40 to IN1
- Picture: open docs/wiring/day03-step11.svg

Column 63 is now the Mega's own 5V. The key needs it later."

  manual "Check it, then power up" \
"Follow each wire with a finger. Three to be sure of:

- The relay board's jumper is off
- The Mega's 5V goes to column 63 and nowhere near the BATT rail
- The power module's jumpers haven't moved: BATT side on 5V, IGN side on OFF

Then:

- Plug the Mega into USB
- Switch the power module on

Day 2's battery lamp should light. If anything smells or gets too hot to touch, switch off straight away."

  cmd "Find the board" \
"Shows the port the upload will use." \
'. lib/loom.sh && port="$(loom_port)" && echo "lib/loom.sh will use: $port"'

  cmd "Read the test sketch" \
"Relay 1 on for two seconds, off for two. Look at setup(): the pin goes HIGH first and becomes an output second." \
"cat day03/bench/relay_click/relay_click.ino"

  cmd "Upload the test sketch" \
"Compiles relay_click and uploads it to the Mega. While it's on there:

- Works: relay 1, on and off by itself
- Works: the battery lamp, which doesn't need the Mega
- Stops: the AUX2 button and its lamp, until Day 4. They're still wired up, but this sketch doesn't look at them" \
". lib/loom.sh && loom_upload day03/bench/relay_click"

  manual "Listen" \
"- Relay 1 should click on, and click off two seconds later
- The little light beside it goes on and off with it

If it's not right:

- Light but no click? The coil side has no power: check JD-VCC, GND and that the power module's on.
- No light? In a second terminal, type ./tools/monitor.command, then type status a few times. If IGN goes between 1 and 0, the Mega's doing its bit, so it's the signal side: check VCC and IN1. Press Ctrl-C there afterwards, or the next upload can't have the port.
- A different relay's clicking? D40 is on the wrong pin."

  manual "Starve the coil" \
"Leave it clicking.

- Pull the red JD-VCC wire out of the BATT rail
- The little light carries on. The clicking stops.
- Put it back: the click comes back

The Mega's still giving the order and the board's still hearing it, but there's nothing left to do the work. A light on a relay board says it's been told to switch. It doesn't say that it did."

  # ── Part 3: wake the ignition rail up ──────────────────────────────
  manual "Wire the ignition feed" \
"Switch off and unplug everything first.

- BATT + rail to K1's middle screw, COM
- K1's right-hand screw, NO, to the IGN + rail
- Jumper from the IGN + rail to j34
- LED: long leg in h34, short leg in h32
- 220 ohm resistor from j32 to the bottom EARTH - rail
- Picture: open docs/wiring/day03-step18.svg

Right-hand is with the screws at the top. Check it against the symbol on your board: the arm rests on NC, and NO is the other one.

Tighten each screw, then give the wire a gentle tug."

  manual "Watch the rail wake up" \
"- Plug the Mega in and switch the power module on
- The new LED should come on with each click, and go off again

That's the ignition rail, fed for the first time. If the LED's on when the relay is off, the wire's in NC instead of NO."

  # ── Part 4: the key ────────────────────────────────────────────────
  explain "Why the key needs a resistor" \
"Most of the loom's buttons will switch to earth, like Day 2's. The lock is the odd one out: on a mo.unit the key feeds it a positive, so ours does too. Key on, 5V goes to D22.

Key off, D22 is joined to nothing, and a pin joined to nothing drifts. It can read HIGH because you waved at it. So a 10k resistor ties it to earth. It's weak enough that the key wins easily, and strong enough to hold the pin LOW when the key's off."

  manual "Wire the key" \
"Switch off and unplug everything first.

- Mega D22 to a61
- One key wire to c63, the Mega's 5V
- The other key wire to e61
- 10k resistor from d61 to d57
- Jumper from a57 to the top EARTH - rail
- Picture: open docs/wiring/day03-step21.svg

Check that resistor before you power up. A 10 ohm is nearly identical: its fourth stripe is gold where the 10k's is red. I fitted a 10 ohm, and it smoked. The right one stays stone cold.

Either key wire can go in either hole: it's only a switch. If the ends are too floppy for the breadboard, twist each one round the pin of a jumper wire and tape it.

The key goes to the Mega's 5V, not to the BATT rail."

  explain "The first proper firmware" \
"Until now each day's had its own little sketch. This one stays, and gains a module a day. It's in firmware/loom:

- pins.h: every pin, the same as the pin map
- ignition: decides if the bike's on. No pins in it at all.
- relays: the only file that knows LOW means on
- console: answers what you type
- loom.ino: joins them up

Keeping the deciding away from the pins means the Mac can test it with no Mega plugged in."

  cmd "Test the logic on the Mac" \
"Runs every test in the repo. The controller's own are on the test_loom.cpp line: the key turning, the key bouncing, and typed commands." \
"make test"

  cmd "Read the ignition module" \
"About ten lines that matter. The key has to hold still for 30 milliseconds before it counts, so a scratchy contact can't make the relay chatter." \
"cat firmware/loom/src/ignition.h firmware/loom/src/ignition.cpp firmware/loom/loom.ino"

  cmd "Upload the controller" \
"Turn the key off, plug the Mega in and switch the power module on, then run this. It compiles the controller and uploads it. While it's on there:

- Works: the key, relay 1 and the ignition LED
- Works: the battery lamp, as ever
- Stops: relay 1 clicking by itself. It waits for the key now
- Still off: the AUX2 button and its lamp, until Day 4" \
". lib/loom.sh && loom_upload firmware/loom"

  manual "Turn the key" \
"Go on, then.

- Key on: click, and the ignition LED lights
- Key off: click, and it goes out
- The battery lamp stays lit either way
- Picture: open docs/wiring/day03-step26.svg

Clicks but no ignition LED? Check K1's COM wire is in the BATT + rail. I left mine out.

That's permanent live and switched live, side by side.

The AUX2 button does nothing today. This firmware doesn't know about buttons until Day 4."

  cmd "Talk to it" \
"Press [r] and the monitor opens in a new window of its own. Click on that window, then:

- Type status and press Enter: with the key off it says LOCK=0 and IGN=0
- Turn the key on and type status again: LOCK=1 and IGN=1
- Try help and version too

Opening the monitor restarts the Mega, so if the key's on, the relay drops out and clicks back in. Leave it open for the next two steps.

No new window? Open a second terminal in this project's folder and type ./tools/monitor.command" \
"open tools/monitor.command"

  # ── Part 5: break it on purpose ────────────────────────────────────
  manual "Pull the ignition feed" \
"Key on, everything running, monitor open.

- Pull the wire to K1's COM out of the BATT rail
- The ignition LED goes out
- Type status: it still says IGN=1
- Turn the key off and on: the relay still clicks
- Put the wire back
- Picture: open docs/wiring/day03-step28.svg

The controller's sure the ignition's on. The rail disagrees. By Day 7 there'll be lights, brake and horn on that rail, and this one wire takes out the lot."

  manual "Pull the key's resistor" \
"- Key off
- Pull the jumper between a57 and the EARTH rail
- Touch the insulation on the D22 wire, or wave a hand near it
- Type status a few times: LOCK should be 0, but it might not be
- Put the jumper back

The ignition might switch itself on, flicker, or do nothing at all. That's the point: with nothing holding the pin LOW, you can't say. An intermittent fault, made to order."

  # ── Part 6: write it down ──────────────────────────────────────────
  cmd "Draw today's loom" \
"Redraws the diagrams and opens Day 3's. Today's parts are in pale yellow." \
"make wiring && open docs/wiring/day03.svg"

  manual "Notes and photos" \
"While it's fresh:

- Jot down anything that tripped you up in day03/NOTES.md
- Take a photo with the key on and the ignition LED lit
- A short video of the click would be good for the blog
- Feel the power module: is it warm, or hot? Write that down too
- Switch the power module off and unplug the adaptor"

  # ── Part 7: put it on GitHub ───────────────────────────────────────
  cmd "Where the repo stands" \
"What's changed locally and the last few commits. Commit anything you want kept before the next step." \
"git status --short && git log --oneline | head -5"

  cmd "Push and tag Day 3" \
"Pushes main and tags where Day 3 ends. It only runs from the main branch. Re-running it moves the tag to where you are now and re-publishes it. This publishes to the public repo, so it's your call." \
'[ "$(git branch --show-current)" = main ] || { echo "You are on $(git branch --show-current). Switch first: git switch main"; exit 1; }; git tag -f -a day-03 -m "Day 3: ignition" && git push -u origin main && git push -f origin day-03'

  explain "What's next" \
"Day 4 is the handlebar controls: a row of buttons, and telling a tap from a press from a hold. That's the day the new buttons are for. Leave today's wiring where it is."
}

dn_main "$@"
