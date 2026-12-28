#!/usr/bin/env bash
# Day 4 – Handlebar controls: a tap, a press and a hold
#   ./day04/teach.sh --help      what's covered, modes, keys
#   ./day04/teach.sh --dry-run   read the whole lesson, run nothing
#   ./day04/teach.sh             do it, step by step
# shellcheck disable=SC2016  # cmd strings run later via bash -c, so $(...) must not expand here
LESSON="$(cd "$(dirname "$0")" && pwd)"
cd "$LESSON/.." || exit 1
# shellcheck source=lib/do-nothing.sh
. lib/do-nothing.sh
# shellcheck source=lib/loom.sh
. lib/loom.sh

DN_TITLE="Day 4 – Handlebar controls: a tap, a press and a hold"
DN_DESC="Fit the breakout, watch one button bounce, teach the controller to tell a tap from a press from a hold, and switch the heated grips. Then build the handlebars: five buttons on a board of their own. Steps 1 to 19 need nothing new, so you can do those while you wait for the post."
DN_DONE="🏍️  All steps finished."

dn_steps() {
  guide "https://github.com/abuxton/mc-loom-sim/blob/main/day04/README.md" "Open today's guide" \
"Today's README has the wiring tables and a picture for each wiring step. Keep it open beside the terminal. If the page isn't there yet, it's in day04/README.md."

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "Let go is HIGH, pressed is LOW" \
"A button joins two wires, and that's all it does. So what does the Mega's pin read when nobody's pressing it?

On Day 3 a 10k resistor held the key's wire LOW. The buttons do it the other way up. INPUT_PULLUP switches on a resistor inside the Mega that holds the pin HIGH, and the button joins it to earth.

- Let go: HIGH
- Pressed: LOW

So each button needs one wire to the Mega and one to earth, and no resistor. The earth can be shared by the lot."

  explain "One press isn't one press" \
"Inside a button, a bit of springy metal hits another bit of metal and bounces. It's over in a few thousandths of a second, so you'd never know, but the Mega looks thousands of times a second and sees every bounce as another press.

On an indicator that's on, off, on, off from one push of your thumb.

The cure's called debouncing: don't believe the pin until it's held still for 30 milliseconds."

  explain "Tap, press, hold, double" \
"A mo.unit gets a lot out of a few buttons by timing your thumb. Ours will too:

- Tap: under a quarter of a second
- Press: from there up to one second
- Hold: one second or more
- Double: two taps, no more than 0.4 seconds apart

On Day 5 a tap on the indicator will be a lane change, a press will be on with auto-cancel, and a hold will be on until you say otherwise. Today we only work out which one it was."

  # ── Part 2: watch one bounce ───────────────────────────────────────
  manual "Get Day 3's bench out" \
"Nothing new to buy for this half. You need:

- Day 3's bench, still wired
- The AUX2 button that's been on it since Day 2
- The GeeekPi breakout, with its pins straight again
- The small screwdriver

Then:

- Key off
- Mega off USB
- Power module off, and its adaptor out of the wall"

  manual "Fit the breakout" \
"No breakout? Leave the wires in the Mega's own sockets and go to the next step.

First, look along its pins from the side and from the end. All straight, none touching. Then:

- Take the six wires out of the Mega, but leave their other ends where they are
- Line the breakout up with the Mega: the double row of pins over the double row of sockets
- Check every pin's started in its socket before you push
- Press it down evenly, a bit at a time, and stop if one side won't go

Now the six wires go in its screw terminals:

- GND: the wire to the main board's EARTH - rail
- 5V: the wire to a63
- 22: the wire to a61, the key
- 32: the wire to a52, the AUX2 button
- 6: the wire to a42, the AUX2 lamp
- 40: the wire to IN1 on the relay board
- Picture: open docs/wiring/day04-step06.svg

Tighten each screw on the metal pin, not the plastic, then give the wire a gentle tug. There are eight GND terminals and they're all the same earth. The red 3V3 ones look a lot like the 5V ones: we don't use those."

  manual "Prove nothing's changed" \
"Day 3's firmware is still on there, so use it before adding anything new.

- Plug the Mega into USB
- Switch the power module on: the battery lamp lights
- Key on: relay 1 clicks, and Day 3's ignition LED lights
- Key off: click, and it goes out

The battery lamp stays lit the whole time, so don't let it fool you.

If it's not right, it's the breakout or one of those six wires, because nothing else has moved:

- Mega's dead? Pull the USB out straight away and check for a bent or misplaced pin.
- No click? In a second terminal, type ./tools/monitor.command, then type status with the key on. LOCK=0 means the key isn't getting through: check 5V first, then 22. Mine was a loose screw on the 5V, which takes out the key and the relay together. LOCK=1 means the relay isn't: check 40.
- Clicks by itself, or won't stay put? The GND wire.

32 and 6 get their turn in a few steps. Key off when you're happy."

  cmd "Find the board" \
"Shows the port the upload will use." \
'. lib/loom.sh && port="$(loom_port)" && echo "lib/loom.sh will use: $port"'

  cmd "Read the bounce sketch" \
"It watches the button's pin as fast as it can, waits for it to stop moving, then says how many times it moved." \
"cat day04/bench/bounce/bounce.ino"

  cmd "Upload the bounce sketch" \
"Compiles bounce and uploads it to the Mega, in place of Day 3's controller. While it's on there:

- Works: the AUX2 button, but only as words in the monitor
- Works: the battery lamp, which doesn't need the Mega
- Stops: the key. No click from relay 1 and no ignition LED, whichever way you turn it
- Stops: the AUX2 lamp

Nothing's broken. The key comes back at step 15, when the controller goes on." \
". lib/loom.sh && loom_upload day04/bench/bounce"

  cmd "Open the monitor" \
"The monitor is a window that shows what the Mega says. Press [r] and it opens in a new window of its own, so this lesson stays here.

- It should say: mc-loom-sim day 4: press the AUX2 button, or type status
- Click on it, type status and press Enter: AUX2=0. Hold the button and do it again: AUX2=1
- Leave it open and put the two windows side by side
- Come back to this one for the next step

No new window? Open a second terminal in this project's folder and type ./tools/monitor.command" \
"open tools/monitor.command"

  manual "Catch it bouncing" \
"With the monitor window open, press the AUX2 button and let go, about twenty times. Quick ones, slow ones, and a few where you barely lean on it.

- Watch the monitor, not the bench: no lamp lights with this sketch on, and the key does nothing
- Each press prints two lines: press, then let go
- A perfect button would say moves: 1 over 0 microseconds every time
- Anything more is bounce
- Type status when you've finished: it's kept the worst one for you, and how many presses it saw
- Write the worst one down: how many moves, and over how many microseconds

There are 1000 microseconds in a millisecond, so our 30 milliseconds is 30000. If yours says 1 every single time, you've got a good button. They're not all like that, and they get worse with age.

Nothing printed at all? Check the button's wires: 32 on the breakout to a52, and j50 to the EARTH - rail.

When you're done, click on the monitor window and press Ctrl-C to stop it, or the next upload can't have the port."

  # ── Part 3: the controller learns about buttons ────────────────────
  cmd "Test the logic on the Mac" \
"Runs every test in the repo. The test_loom.cpp line has the new ones: taps, holds and doubles, right on the edges, plus a pretend button that bounces." \
"make test"

  cmd "Read the button module" \
"button.cpp has never heard of a pin. It's told up or down and what time it is, and answers with what you meant. inputs.cpp is the only one that knows LOW means pressed." \
"cat firmware/loom/src/button.h firmware/loom/src/button.cpp firmware/loom/src/inputs.cpp"

  cmd "Upload the controller" \
"Stop the monitor with Ctrl-C if it's still open, and turn the key off. Then run this. It compiles the controller and uploads it. While it's on there:

- Back: the key, relay 1 and the ignition LED
- Works: the AUX2 button and its lamp, but only with the key on
- Stops: counting bounces. The controller ignores them instead" \
". lib/loom.sh && loom_upload firmware/loom"

  manual "Switch the heated grips on" \
"The power module should still be on, with the battery lamp lit.

- Key off, press AUX2: nothing. No ignition, no grips.
- Key on, press AUX2: the AUX2 lamp comes on, and stays on
- Press it again: off
- Put it on once more, then turn the key off: the grips go off too
- Key back on: they stay off until you ask

On Day 2 you had to keep your finger on it. Now the controller remembers.

If one press sometimes does nothing or flicks on and off, that's worth a note: it's what the 30 milliseconds is meant to stop."

  manual "Tap, press and hold it" \
"Open the monitor again. In a second terminal, in this project's folder, type:

./tools/monitor.command

This time you can talk back. Click on the monitor window, type help and press Enter: there are some new ones. Type status too: it lists every button, and AUX2 is there twice, once in for the button and once out for the lamp. Then use the button:

- Quick tap: aux2: tap
- About half a second: aux2: press
- Keep it down: aux2: hold turns up while your finger's still on it
- Two quick taps: aux2: tap, then aux2: double

The double comes after a tap because the controller can't know there's another one coming. It could wait and see, but then every tap would feel late."

  manual "Press buttons you haven't got" \
"In the monitor window, type these one at a time, with Enter after each:

- press left 100
- press left 500
- press left 1500
- press horn
- status
- release horn

The number's how many milliseconds to hold it for. Without one, it stays down until you release it, so status should say HORN=1.

The rest of the loom can't tell these from a real button. Handy when there's a part missing, and it'll be handy on Day 11 for finding out if a fault's in the button or after it."

  manual "No buttons yet? Stop here" \
"That's everything you can do without the new buttons.

- Switch the power module off
- Unplug the Mega
- Put the kettle on

When they turn up, carry on from here:

- ./day04/teach.sh --from 20"

  # ── Part 4: the handlebars ─────────────────────────────────────────
  manual "Get the handlebar parts out" \
"You need:

- Push buttons: 5, the sort with four legs
- Half-size breadboard: 1. The Pi Hut's Let it Glow calendar came with two.
- Male-to-male jumper wires: 11
  - 5 long ones, for the signals
  - 1 long black one, for the earth
  - 5 short ones, for the buttons' earths

Why a second board? The big one's nearly full, and Day 5 wants room for lamps. Real handlebars are on the end of their own bit of loom too.

Small 6 mm buttons and big 12 mm ones both fit the same columns."

  manual "Unplug everything" \
"- Key off
- Mega off USB
- Power module off, and its adaptor out of the wall"

  manual "Earth the handlebars" \
"Put the small board beside the Mega. Turn it so row a is at the top and column 30 is on the left, the same way round as the big one.

- Main board's top EARTH - rail, near the power module (top-16 in the picture), to the small board's bottom - rail
- Picture: open docs/wiring/day04-step22.svg

One wire, for all five buttons. Nothing goes to either + rail on the small board."

  manual "Fit the five buttons" \
"Each one sits across the middle gap, legs two columns apart. Then a short wire from row j to the bottom - rail.

The colours are mine, one for each button. Use whatever you've got, but if both of a button's wires match, you'll thank yourself later. Keep red for power, 5V or 3.3V, and don't use it for a button. Black's for earth.

- LEFT: columns 29 and 27, then yellow, j27 to the - rail
- RIGHT: columns 23 and 21, then white, j21 to the - rail
- LIGHT: columns 17 and 15, then green, j15 to the - rail
- START: columns 11 and 9, then grey, j9 to the - rail
- HORN: columns 5 and 3, then orange, j3 to the - rail
- Picture: open docs/wiring/day04-step23.svg

Count the columns twice, from the printed numbers. One hole out and the wire isn't touching the button's leg at all.

Use whichever - rail hole's nearest. Press each button down until it's flat on the board: the legs are springy and like to pop out."

  manual "Wire the five signals" \
"All in the top row, a.

- Mega D23 to a29, LEFT: yellow
- Mega D24 to a23, RIGHT: white
- Mega D25 to a17, LIGHT: green
- Mega D26 to a11, START: grey
- Mega D27 to a5, HORN: orange
- Picture: open docs/wiring/day04-step24.svg

On the breakout they're the terminals marked 23 to 27, all in a row next to the key's 22. No breakout? On the bare Mega, D23 is beside D22, D24 and D25 are the next pair down, then D26 and D27.

The two wires on each button are on opposite corners. The legs are joined in pairs inside, and opposite corners are never the same pair.

So a button's two wires are never in the same column. The signal's in row a and the earth's in row j, two columns to the right: a29 and j27, a23 and j21, and so on. Put them both in the same column and the button's most likely pressed for good, whether you touch it or not."

  manual "Check it, then power up" \
"Follow each wire with a finger. Three to be sure of:

- Nothing on the small board goes to a + rail
- The Mega's 5V has only the wire from Day 3 on it
- The small board's one earth wire is in a - rail at both ends

Then:

- Plug the Mega into USB
- Switch the power module on
- Key on

If anything smells or gets too hot to touch, switch off straight away."

  manual "Try every button" \
"Unplugging the Mega stopped the monitor, so open it again in the second terminal:

./tools/monitor.command

Then press the buttons one at a time, left to right.

- Each one should say its own name: left, right, light, start, horn
- Hold LEFT and type status: LEFT=1
- Let go and type it again: LEFT=0
- Picture: open docs/wiring/day04-step26.svg

Still waiting for buttons? A spare jumper does the same job, because joining two wires is all a button does. Touch it across these, one at a time, and take it away to let go:

- LEFT: b29 to i27
- RIGHT: b23 to i21
- LIGHT: b17 to i15
- START: b11 to i9
- HORN: b5 to i3

If it's not right:

- Nothing from any of them? The small board's earth wire.
- Nothing from one? Its signal wire, its earth wire, or a leg that's folded under.
- The wrong name? Two signal wires are swapped.
- It says hold on its own? Its two wires are on the same pair of legs, or it's in sideways.

No lamps yet. They get their proper jobs from Day 5."

  # ── Part 5: break it on purpose ────────────────────────────────────
  manual "Pull the handlebar earth" \
"Everything running, monitor open.

- Pull the small board's one earth wire out of its - rail
- Try all five buttons: nothing
- Hold LEFT and type status: LEFT=0, so the Mega can't see it
- Try AUX2: still works
- Put the wire back
- Picture: open docs/wiring/day04-step27.svg

Five dead buttons could be five bad buttons, but it isn't, is it? When a lot goes at once, look for what they share."

  manual "Chafe a wire" \
"This one only goes to earth, so it's safe with everything on.

- Pull LEFT's signal wire out of a29
- Push that end into the small board's bottom - rail
- The monitor says left: hold, once, with nobody touching it
- Type status: LEFT=1, and it stays there
- Press the real LEFT button: no difference
- Put the wire back in a29
- Picture: open docs/wiring/day04-step28.svg

That's a wire that's rubbed through its insulation and touched the frame. A broken wire is a button that never works. A chafed one is a button that never lets go. Now imagine it's the starter."

  # ── Part 6: write it down ──────────────────────────────────────────
  cmd "Draw today's loom" \
"Redraws the diagrams and opens Day 4's. Today's parts are in pale yellow." \
"make wiring && open docs/wiring/day04.svg"

  manual "Notes and photos" \
"While it's fresh:

- Jot down anything that tripped you up in day04/NOTES.md
- The worst bounce from step 12: how many moves, and how long
- Take a photo of the handlebar board
- Switch the power module off and unplug the adaptor"

  # ── Part 7: put it on GitHub ───────────────────────────────────────
  cmd "Where the repo stands" \
"What's changed locally and the last few commits. Commit anything you want kept before the next step." \
"git status --short && git log --oneline | head -5"

  cmd "Push and tag Day 4" \
"Pushes main and tags where Day 4 ends. It only runs from the main branch. Re-running it moves the tag to where you are now and re-publishes it. This publishes to the public repo, so it's your call." \
'[ "$(git branch --show-current)" = main ] || { echo "You are on $(git branch --show-current). Switch first: git switch main"; exit 1; }; git tag -f -a day-04 -m "Day 4: handlebar controls" && git push -u origin main && git push -f origin day-04'

  explain "What's next" \
"Day 5 is indicators and hazards: amber lamps, two more relays, and a flasher that never stops to wait. Leave today's wiring where it is."
}

dn_main "$@"
