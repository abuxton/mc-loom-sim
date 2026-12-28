#!/usr/bin/env bash
# Day 2 – Bench, power and earth
#   ./day02/teach.sh --help      what's covered, modes, keys
#   ./day02/teach.sh --dry-run   read the whole lesson, run nothing
#   ./day02/teach.sh             do it, step by step
# shellcheck disable=SC2016  # cmd strings run later via bash -c, so $(...) must not expand here
LESSON="$(cd "$(dirname "$0")" && pwd)"
cd "$LESSON/.." || exit 1
# shellcheck source=lib/do-nothing.sh
. lib/do-nothing.sh
# shellcheck source=lib/loom.sh
. lib/loom.sh

DN_TITLE="Day 2 – Bench, power and earth"
DN_DESC="Fit the breakout to the Mega, set up the breadboard power module as the bike's battery, and make a battery rail and an earth rail. Light a lamp from the battery with no Arduino involved, break its earth on purpose, then join the Mega's earth to the bench and use a button to light an LED."
DN_DONE="🏍️  All steps finished."

dn_steps() {
  guide "https://github.com/abuxton/mc-loom-sim/blob/main/day02/README.md" "Open today's guide" \
"Today's README has the wiring tables and a picture of the breadboard for each wiring step. Keep it open beside the terminal. If the page isn't there yet, it's in day02/README.md."

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "Battery and earth" \
"Every circuit on a bike is a loop: out of the battery, through a switch or relay, through the bulb, and back to the battery. The way back is the earth, and on most bikes that's the frame and engine as well as some wire. So one bad earth can take out several things at once. Today's bench has a battery rail and an earth rail, and nearly everything we add from here on goes between a feed and that earth."

  explain "Why the relays can't live on USB" \
"The Mac's USB port gives the Mega 500 mA at most. The kit's relay datasheet says 71.4 mA for a 5V coil, so:

- 5 relays on is about 357 mA
  (ignition, low beam, an indicator, brake and horn)
- All 8 on is about 571 mA

That's before a single lamp. So the relays get their own supply on Day 3, and today we set it up."

  explain "The power module's two sockets" \
"The breadboard power module (MB102) has two sockets, and only one takes power:

- Round barrel socket: power goes IN here. 6.5 to 9V, centre positive.
- USB socket: this is an OUTPUT, for powering other things.
  ELEGOO's datasheet says not to try to power the module through it.

The module turns the 9V into 5V, and will give 700 mA at the most. The 9V stays in that socket: only 5V goes on the rails."

  # ── Part 2: the bench ──────────────────────────────────────────────
  manual "Get the parts out" \
"You need:

- The Mega and its USB cable
- The GeeekPi breakout
- The big breadboard
- The MB102 power module
- The kit's 9V 1A adaptor
- LEDs: 2, any colour
- 220 ohm resistors: 2 (red, red, black, black, brown)
- Push button: 1
- Jumper wires: a handful

Check the adaptor's label says 9V DC with the centre positive, and that the plug fits your wall."

  manual "Unplug everything" \
"- Mega off USB
- Adaptor out of the wall

Same rule as the bike: battery off before you touch the loom. It goes for every wiring step from here on."

  manual "Fit the breakout to the Mega" \
"- Look along the breakout's pins first: they should all be straight
- Line the breakout's pins up with the Mega's sockets
- Check the labels match at both ends before you push
- Press it down evenly, a bit at a time, until it's seated
- If it won't go, stop and look for a bent pin

Now every Mega pin has a screw terminal, which is as close as we'll get to the terminal blocks on a mo.unit."

  manual "Set the power module's jumpers" \
"There's a little jumper at each side, with 5V, OFF and 3.3V beside it.

- ONE side on 5V: that's the battery rail
- The OTHER side on OFF: that's going to be the ignition rail
- Neither on 3.3V

The ignition rail stays dead until Day 3's relay feeds it."

  manual "Fit the power module" \
"- Check the module's button is off and nothing's plugged in
- Push it onto the end of the breadboard, pins in the rails on both sides
- Match - to the blue line, on BOTH sides
- Match + to the red line, on BOTH sides
- Label the rails with tape: BATT, IGN and EARTH
- Picture: open docs/wiring/day02-step09.svg

Get it backwards and every rail is the wrong way round."

  manual "Wire the battery lamp" \
"Still unpowered.

- Red jumper from the BATT + rail to hole a28
- LED long leg in e28, short leg in e26
- 220 ohm resistor from a26 to the - rail on the same side
- Picture: open docs/wiring/day02-step10.svg

Any empty columns will do. These are the ones in the picture.

Battery, lamp, resistor, earth. No Mega in it at all."

  manual "Switch the battery on" \
"- Plug the adaptor into the round socket, then the wall
- Press the module's button
- The module's green light and your LED should both come on
- Picture: open docs/wiring/day02-step11.svg

Nothing? Switch off, then check:

- The jumper on that side is on 5V
- The LED is the right way round
- The resistor really is on the - rail

If anything smells or gets too hot to touch, switch off straight away."

  # ── Part 3: break it on purpose ────────────────────────────────────
  manual "Prove the ignition rail is dead" \
"- Switch off
- Move the red jumper's rail end to the + rail on the OFF side
- Switch on: the LED should stay dark
- Switch off and put the jumper back on BATT
- Picture: open docs/wiring/day02-step12.svg

Dark is what every ignition-fed circuit does with the key out. If it lights, that side's jumper isn't on OFF."

  manual "Break the earth" \
"- Switch on, so the LED lights
- Pull the resistor out of the - rail: out it goes
- Put the resistor back, then switch off

The battery's fine, the lamp's fine and there's still 5V on the feed. That's an earth fault. Remember how it looks, because it's coming back on Day 11."

  # ── Part 4: bring the Mega in ──────────────────────────────────────
  explain "Join the earths, not the 5Vs" \
"The Mega runs from USB and the bench runs from the power module: two supplies. They need one earth between them, or the Mega's signals have no way back. But never join the Mega's 5V to the BATT rail. That's two supplies pushing against each other, and one of them is your Mac's USB port. So one wire, GND to earth, and that's it."

  manual "Wire the button and the lamp" \
"Everything off and unplugged. Use the pin labels printed on the breakout.

- Mega GND (any GND terminal) to the EARTH - rail
- Button across the middle gap: columns 52 and 50, rows e and f
- D32 to a52, one leg of the button
- j50, the leg diagonally opposite, to the bottom EARTH - rail
- Second LED: long leg in e42, short leg in e40
- D6 to a42
- 220 ohm resistor from a40 to the EARTH - rail
- Picture: open docs/wiring/day02-step15.svg

The two - rails are the same earth: the power module joins them.

Give every screw terminal a gentle tug."

  manual "Check it before it's powered" \
"Follow each wire with a finger against the table in the README. Two to be sure of:

- Nothing goes to the Mega's 5V terminal
- Nothing from the BATT rail goes to the Mega

Then power up:

- Plug the Mega into USB
- Switch the power module on"

  cmd "Find the board" \
"Shows the port the upload will use. If it finds nothing, check the USB cable, then that the breakout is seated." \
'. lib/loom.sh && port="$(loom_port)" && echo "lib/loom.sh will use: $port"'

  cmd "Read the sketch" \
"Short one. The bit to look for is INPUT_PULLUP: the Mega holds the pin HIGH, and the button pulls it down to earth, so pressed reads LOW." \
"cat day02/bench/button_led/button_led.ino"

  cmd "Upload the sketch" \
"Compiles button_led and uploads it to the Mega. While it's on there:

- Works: the AUX2 button and its lamp
- Works: the battery lamp, which doesn't need the Mega at all
- Stops: Day 1's hello, with its uptime and saying things back" \
". lib/loom.sh && loom_upload day02/bench/button_led"

  manual "Press the button" \
"- Hold it: the AUX2 lamp lights
- Let go: it goes out

If it's not right:

- Lit all the time? Check the button's two wires are on legs
  diagonally opposite each other.
- Nothing happens? Check the GND wire first."

  cmd "Watch it on serial" \
"Press [r] and the monitor opens in a new window of its own. Then:

- Press the button a few times: each press should count up by one
- Click on the monitor window, type status and press Enter: AUX2=0 for the button and the lamp, and the count so far
- Hold the button and type status again: both say AUX2=1

If the count sometimes jumps by two or three, that's the button's contacts bouncing, and it gets fixed on Day 4. Leave the monitor open for the next step.

No new window? Open a second terminal in this project's folder and type ./tools/monitor.command" \
"open tools/monitor.command"

  manual "Pull the shared earth" \
"The good one. Leave everything on.

- Pull the wire between the Mega's GND and the EARTH rail
- The battery lamp should stay lit
- The button and the AUX2 lamp should both stop working
- Hold the button and type status in the monitor: AUX2=0, so the Mega can't see it
- Put the wire back: they should both recover
- Picture: open docs/wiring/day02-step22.svg

Two faults, one cause, and you haven't touched either of them. Look for what they share."

  # ── Part 5: write it down ──────────────────────────────────────────
  cmd "Draw today's loom" \
"Redraws the diagrams and opens Day 2's. Today's parts are in pale yellow, on top of Day 1's." \
"make wiring && open docs/wiring/day02.svg"

  manual "Notes and photos" \
"While it's fresh:

- Jot down anything that tripped you up in day02/NOTES.md
- Take a photo of the bench with the AUX2 lamp lit
- Switch the power module off and unplug the adaptor"

  # ── Part 6: put it on GitHub ───────────────────────────────────────
  cmd "Where the repo stands" \
"What's changed locally and the last few commits. Commit anything you want kept before the next step." \
"git status --short && git log --oneline | head -5"

  cmd "Push and tag Day 2" \
"Pushes main and tags where Day 2 ends. It only runs from the main branch. Re-running it moves the tag to where you are now and re-publishes it. This publishes to the public repo, so it's your call." \
'[ "$(git branch --show-current)" = main ] || { echo "You are on $(git branch --show-current). Switch first: git switch main"; exit 1; }; git tag -f day-02 && git push -u origin main && git push -f origin day-02'

  explain "What's next" \
"Day 3 is the ignition: the key switch, the relay board and the first proper firmware. The first relay's job is to feed that dead ignition rail. Leave today's wiring where it is, because it all gets used."
}

dn_main "$@"
