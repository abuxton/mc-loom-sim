#!/usr/bin/env bash
# Day 5 – Indicators and hazards: a flasher that never stops to wait
#   ./day05/teach.sh --help      what's covered, modes, keys
#   ./day05/teach.sh --dry-run   read the whole lesson, run nothing
#   ./day05/teach.sh             do it, step by step
# shellcheck disable=SC2016  # cmd strings run later via bash -c, so $(...) must not expand here
LESSON="$(cd "$(dirname "$0")" && pwd)"
cd "$LESSON/.." || exit 1
# shellcheck source=lib/do-nothing.sh
. lib/do-nothing.sh
# shellcheck source=lib/loom.sh
. lib/loom.sh

DN_TITLE="Day 5 – Indicators and hazards: a flasher that never stops to wait"
DN_DESC="Flash one lamp the wrong way and the right way, then give the left and right buttons their proper jobs: a lane change, an indicator that cancels itself, and hazards that work with the key off. Steps 1 to 18 need one LED and one wire. The rest needs four yellow LEDs and a spare half-size breadboard."
DN_DONE="🏍️  All steps finished."

dn_steps() {
  guide "https://github.com/abuxton/mc-loom-sim/blob/main/day05/README.md" "Open today's guide" \
"Today's README has the wiring tables and a picture for each wiring step. Keep it open beside the terminal. If the page isn't there yet, it's in day05/README.md."

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "The indicators don't need the key" \
"On Day 3 the key switched relay 1, and relay 1 fed the ignition rail. So you'd think the indicators go on that rail with everything else.

They don't. They're fed straight from the battery, because hazards have to work on a bike that's been switched off at the side of the road.

- Relay 5, left: fed from BATT
- Relay 6, right: fed from BATT

It's the controller that says no when the key's off. The wiring doesn't stop you, the code does."

  explain "How fast is a flasher?" \
"The UK rules, the Road Vehicles Lighting Regulations 1989, want between 60 and 120 flashes a minute, and a way for the rider to tell they're on.

- Ours: 90 a minute, right in the middle. A third of a second on, a third off
- Our tell-tale: one green LED that flashes for either side

An old bike does this with a flasher can that heats up and clicks. Ours clicks as well, but that's two relays doing as they're told."

  explain "Never stop to wait" \
"The easy way to flash a lamp is on, wait, off, wait. Arduino's word for wait is delay(), and it does exactly that: the whole Mega stops. It can't see a button, a key or a brake until it's finished.

The other way is to never wait at all. Every time round the loop, look at the clock and ask which half of the flash we're in. Set the lamp to match, and carry on.

In a few steps you'll do both and see which one notices your thumb."

  explain "What your thumb means" \
"Day 4 taught the controller a tap, a press and a hold. Today they do something:

- Tap: lane change. Three flashes and it stops
- Press, up to a second: on, and it cancels itself after 20 seconds
- Hold, a second or more: on until you turn it off
- The same side again: off
- The other side: swaps over
- Both together for two seconds: hazards. The same again turns them off

That's how a mo.unit does it, apart from the last bit. Its manual doesn't say how you stop the hazards, so that one's our choice."

  # ── Part 2: one lamp, two ways ─────────────────────────────────────
  manual "Get the parts out" \
"For the first half:

- Day 4's bench, still wired
- Green LED: 1
- 220 ohm resistor: 1
- Male-to-male jumper wire: 1

For the second half:

- Yellow LEDs: 4. They're the amber indicators
- 220 ohm resistors: 4
- Half-size breadboard: 1, for the lamps
- Male-to-male jumper wires: 8
  - 2 red, for power
  - 2 black, for earth
  - 2 yellow, for left
  - 2 white, for right
- Male-to-female jumper wires: 2, one yellow and one white

Read the stripes on every resistor. You want red, red, black, black, brown. If the fourth stripe's gold or silver it's the wrong one, and we know what happens then.

The kit has five yellow LEDs. If one's your battery lamp, that leaves exactly four."

  manual "Unplug everything" \
"- Key off
- Mega off USB
- Power module off, and its adaptor out of the wall"

  manual "Wire the tell-tale" \
"The little green light on the dash. It goes on the main board, between the AUX2 button and the AUX2 lamp.

- Mega D7 to a48
- Green LED: long leg e48, short leg e46
- 220 ohm resistor: b46 to the top EARTH - rail
- Picture: open docs/wiring/day05-step08.svg

On the breakout, 7 is the terminal right above the 6 you used for AUX2. Give the wire a tug once the screw's down."

  manual "Check it, then power up" \
"- Long leg of the LED in the same column as the wire from D7
- Resistor from the short leg's column to the blue rail, not the red one

Then:

- Plug the Mega into USB
- Switch the power module on

If anything smells or gets too hot to touch, switch off straight away."

  cmd "Find the board" \
"Shows the port the upload will use." \
'. lib/loom.sh && port="$(loom_port)" && echo "lib/loom.sh will use: $port"'

  cmd "Read the flasher sketch" \
"Find flashWithDelay and flashWithMillis. They flash the same lamp at the same speed. The first looks at the button once for every flash. The second looks thousands of times a second." \
"cat day05/bench/flasher/flasher.ino"

  cmd "Upload the flasher sketch" \
"Compiles flasher and uploads it to the Mega, in place of Day 4's controller. While it's on there:

- Works: the green tell-tale, which starts flashing straight away
- Works: the LEFT button, but only as words in the monitor
- Works: the battery lamp, which doesn't need the Mega
- Stops: the key. No click from relay 1 and no ignition LED
- Stops: AUX2, the heated grips
- Stops: the other four handlebar buttons

Nothing's broken. They come back at step 17, when the controller goes on." \
". lib/loom.sh && loom_upload day05/bench/flasher"

  cmd "Open the monitor" \
"Press [r] and the monitor opens in a window of its own.

- It should say: mc-loom-sim day 5: tap LEFT ten times, then type status
- Click on it, type status and press Enter: it says using delay, and seen 0
- Leave it open and put the two windows side by side

You might notice the answer's a bit late. That's the first clue.

No green light, and status says state and LOCK? That's Day 4's controller, so the upload didn't go on. Press Ctrl-C in the monitor and run step 12's upload again:

. lib/loom.sh && loom_upload day05/bench/flasher

No new window? Open a second terminal in this project's folder and type ./tools/monitor.command" \
"open tools/monitor.command"

  manual "Miss some taps" \
"Watch the green light while you do this. It flashes the same the whole way through.

- Tap LEFT ten times, quick ones, not in time with the flash
- Type status: how many did it see?
- Type millis and press Enter. That swaps to the other way, and starts the count again
- Tap LEFT ten times again
- Type status: how many this time?
- Write both numbers down

With delay it only looks once per flash, so it misses any tap that's been and gone in between. With millis it should get all ten.

Now imagine the button it missed was the brake.

- No numbers at all, even with millis? Hold LEFT and type status. LEFT=0 means the handlebar wiring, so go back to Day 4's checks
- No green light? The LED's the wrong way round, or its wire's not in 7

When you're done, click on the monitor window and press Ctrl-C to stop it, or the next upload can't have the port."

  # ── Part 3: the controller learns to indicate ──────────────────────
  cmd "Test the logic on the Mac" \
"Runs every test in the repo. The test_loom.cpp line has the new ones. A pretend rider works the buttons and the tests count the flashes: three for a tap, twenty seconds for a press, and both thumbs landing at different times." \
"make test"

  cmd "Read the indicator module" \
"The whole flasher is one line, in lit(). How long since it started, and are we in the lit half or the dark half? Everything else in there is working out what you meant." \
"cat firmware/loom/src/indicators.h firmware/loom/src/indicators.cpp"

  cmd "Upload the controller" \
"Stop the monitor with Ctrl-C if it's still open, and turn the key off. Then run this. While it's on there:

- Back: the key, relay 1 and the ignition LED
- Back: all six buttons, and the heated grips
- Works: left and right, on the green tell-tale
- Stops: the tell-tale flashing by itself. It waits to be asked now
- Stops: the count of taps, and the words delay and millis" \
". lib/loom.sh && loom_upload firmware/loom"

  manual "Indicate with one lamp" \
"No amber lamps yet, so watch the green one. Open the monitor again in a second terminal:

./tools/monitor.command

Click on it and type status first. There's a new line at the end: turn off. Then turn the key on and try these, one at a time:

- Quick tap on LEFT: three flashes, and it stops
- Press RIGHT for about half a second: it keeps going. Type status, and it says how long's left
- Tap RIGHT again: off
- Hold LEFT for over a second: it keeps going, and status doesn't give a time
- Press RIGHT: it swaps over
- Turn the key off: it stops

One green light can't tell you which side it is. The monitor can: indicators: left.

It comes on the moment you press, before it knows if that's a tap or a hold. Waiting to find out would make it feel slow.

You can stop here for the day if you like. Switch the power module off, unplug the Mega, and carry on with:

- ./day05/teach.sh --from 19"

  # ── Part 4: the lamps ──────────────────────────────────────────────
  manual "Unplug it all again" \
"- Key off
- Close the monitor with Ctrl-C
- Mega off USB
- Power module off, and its adaptor out of the wall"

  manual "Wire relays 5 and 6" \
"Two signals from the Mega, then two feeds from the battery.

- Mega D44 to IN5: yellow, male-to-female
- Mega D45 to IN6: white, male-to-female
- BATT + rail to K5's middle screw, COM: red
- BATT + rail to K6's middle screw, COM: red
- Picture: open docs/wiring/day05-step20.svg

BATT is the top + rail, the one the battery lamp's on. Not the bottom one: that's IGN, and it dies with the key.

IN5 is four pins along from IN1. Count them against the printed labels. On the breakout, 44 and 45 are in different blocks: the evens are in one and the odds in the next.

Tug each wire in the screw terminals. We've had one loose screw already."

  manual "Earth the lamp board" \
"The second small board is the lamps. Same way round as the others: row a at the top, column 30 on the left.

- Main board's bottom EARTH - rail to the lamp board's top - rail: black
- Lamp board's top - rail to its own bottom - rail: black
- Picture: open docs/wiring/day05-step21.svg

The two - rails on a small board aren't joined until you join them. Nothing goes to either + rail."

  manual "Fit the four lamps" \
"Front lamps in the top half, rear lamps in the bottom half, left on the left.

- FRONT LEFT: long leg e29, short leg e27. Resistor a27 to the top - rail
- FRONT RIGHT: long leg e11, short leg e9. Resistor a9 to the top - rail
- REAR LEFT: long leg h29, short leg h27. Resistor j27 to the bottom - rail
- REAR RIGHT: long leg h11, short leg h9. Resistor j9 to the bottom - rail

Then the wires that run from the front of the bike to the back:

- b29 to f29, left: yellow
- b11 to f11, right: white
- Picture: open docs/wiring/day05-step22.svg

Each lamp has its own resistor. Four LEDs, four resistors, all red, red, black, black, brown.

The gap in the middle's for the headlamp, the rear light and the brake light later on."

  manual "Feed the lamps" \
"From the relays to the front lamps. The wires you've just fitted carry it on to the back.

- K5's right-hand screw, NO, to a29: yellow
- K6's right-hand screw, NO, to a11: white
- Picture: open docs/wiring/day05-step23.svg

NO is normally open: nothing gets through until the relay's on. Put it in NC by mistake and the lamps are on all the time, except when they're meant to be."

  manual "Check it, then power up again" \
"Follow each wire with a finger. The ones to be sure of:

- Both red wires go from the top + rail to a middle screw, and nowhere else
- Neither red wire goes near the Mega
- Nothing's in a + rail on the lamp board
- The lamp board's earth is in a - rail at both ends

Then:

- Switch the power module on. The four lamps should stay dark
- Plug the Mega into USB
- Key on: relay 1 clicks, and the ignition LED lights

Lamps on before you've touched anything? Power off. They're in NC, or straight on the + rail.

If anything smells or gets too hot to touch, switch off straight away."

  manual "Left and right" \
"Open the monitor again in the second terminal:

./tools/monitor.command

- Hold LEFT for over a second: relay 5 ticks, and both left lamps flash with the green one
- Tap LEFT: off
- Do the same with RIGHT: relay 6
- Tap one side: three flashes
- Type status a few times while one's going: TURNL flicks between 1 and 0, but the turn line stays put
- Picture: open docs/wiring/day05-step25.svg

That ticking's the real thing. Old bikes and cars tick because there's a relay in there.

If it's not right:

- Ticks but no lamps on that side? The red wire to COM, or the wire from NO
- One lamp of the two? That LED's in backwards, or the front-to-rear wire
- No tick, but the green light flashes? The wire to IN5 or IN6
- The wrong side? The two signal wires are swapped, or the two NO wires"

  manual "Let it cancel itself" \
"Twenty seconds is a long time to stand there, so shorten it. In the monitor:

- Type get. It answers: cancel 20
- Type set cancel 10
- Press LEFT for half a second, let go, and count: it stops by itself after ten
- Type set cancel off
- Tap LEFT: it stays on. With nothing to cancel it, a tap's the same as a press
- Tap LEFT again to stop it

Now see if it remembers:

- Type set cancel 30
- Close the monitor with Ctrl-C, pull the Mega's USB out, and plug it back in
- Open the monitor again and type get. It should answer: cancel 30
- Type set cancel 20 to put it back

It's kept in the EEPROM, a bit of memory in the Mega that survives being unplugged. The choices are off, 10, 20 and 30.

On a mo.unit the brake stops the countdown too. Ours will when it's got a brake, on Day 7."

  manual "Hazards" \
"Key on, nothing flashing.

- Hold LEFT and RIGHT together for two seconds: all four lamps, both relays, and the green one
- One side might blink first. Your thumbs never land together, and it can't know the other one's coming
- Press LEFT on its own: nothing changes
- Turn the key off: relay 1 drops out and the ignition LED goes off, but the hazards carry on
- Type status. It should answer with state OFF at the top and turn hazards at the bottom
- Hold both again for two seconds: they stop
- Try to start them with the key still off: they won't
- Picture: open docs/wiring/day05-step27.svg

That's why those two red wires go to BATT. If they'd gone to the IGN rail, turning the key would have killed them.

You need the key to start them and not to stop them. That's our choice, so nobody sets them off on a parked bike.

Only got one free hand? Type press left and then press right. Wait two seconds, then release left and release right."

  # ── Part 5: break it on purpose ────────────────────────────────────
  manual "Pull the lamp board's earth" \
"Key on, hazards going.

- Pull the lamp board's black wire out of the main board's - rail
- Four dark lamps
- Listen: both relays are still ticking. The green light's still flashing
- Type status. It still says turn hazards. As far as the controller knows, it's all fine
- Put the wire back
- Picture: open docs/wiring/day05-step28.svg

Day 4's bad earth took out five buttons. This one takes out four lamps. When a lot goes at once, look for what they share. If the relay's ticking, start at the lamp end."

  manual "Lose a rear lamp" \
"Hazards off. Hold LEFT until it's on for good.

- Pull the yellow front-to-rear wire out of f29, and keep the loose end away from everything else
- Front left flashes. Rear left doesn't
- The tell-tale carries on as if nothing's happened
- Put the wire back
- Picture: open docs/wiring/day05-step29.svg

From the saddle you'd never know, and the car behind doesn't either. The controller's told the relay what to do, but it never checks that a lamp lit. On Day 10 it learns to, and a dead lamp will double the flash rate."

  # ── Part 6: write it down ──────────────────────────────────────────
  cmd "Draw today's loom" \
"Redraws the diagrams and opens Day 5's. Today's parts are in pale yellow." \
"make wiring && open docs/wiring/day05.svg"

  manual "Notes and photos" \
"While it's fresh:

- Jot down anything that tripped you up in day05/NOTES.md
- The two numbers from step 14: how many taps out of ten, with delay and with millis
- Take a photo with the hazards lit. It might take a few goes to catch them
- A full-size photo's best, if it's going in the blog
- Turn the hazards off, switch the power module off and unplug the adaptor"

  # ── Part 7: put it on GitHub ───────────────────────────────────────
  cmd "Where the repo stands" \
"What's changed locally and the last few commits. Commit anything you want kept before the next step." \
"git status --short && git log --oneline | head -5"

  cmd "Push and tag Day 5" \
"Pushes main and tags where Day 5 ends. It only runs from the main branch. Re-running it moves the tag to where you are now and re-publishes it. This publishes to the public repo, so it's your call." \
'[ "$(git branch --show-current)" = main ] || { echo "You are on $(git branch --show-current). Switch first: git switch main"; exit 1; }; git tag -f -a day-05 -m "Day 5: indicators and hazards" && git push -u origin main && git push -f origin day-05'

  explain "What's next" \
"Day 6 is lights: low beam, high beam, a rear light and the blue one on the dash. The LIGHT button gets its job, and the gap in the middle of the lamp board gets filled. Leave today's wiring where it is."
}

dn_main "$@"
