#!/usr/bin/env bash
# Day 1 – Setup: from a box of bits to a blinking Mega
#   ./day01/teach.sh --help      what's covered, modes, keys
#   ./day01/teach.sh --dry-run   read the whole lesson, run nothing
#   ./day01/teach.sh             do it, step by step
# shellcheck disable=SC2016  # cmd strings run later via bash -c, so $(...) must not expand here
LESSON="$(cd "$(dirname "$0")" && pwd)"
cd "$LESSON/.." || exit 1
# shellcheck source=lib/do-nothing.sh
. lib/do-nothing.sh
# shellcheck source=lib/loom.sh
. lib/loom.sh

DN_TITLE="Day 1 – Setup: from a box of bits to a blinking Mega"
DN_DESC="Unbox the kit and check it against the parts list, install arduino-cli and the AVR core (plus Rosetta 2 on an Apple Silicon Mac), find the Mega on USB, and upload two small sketches: a flasher that blinks at proper indicator speed, and a hello that talks back over serial. Then put the repo on GitHub and tag Day 1. No wiring yet: today is all about getting the tools to talk to the board."
DN_DONE="🏍️  All steps finished."

dn_steps() {
  guide "https://github.com/abuxton/mc-loom-sim/blob/main/day01/README.md" "Open today's guide" \
"Today's README has the wiring tables and diagrams. Keep it open beside the terminal and use it alongside these steps. If nothing opens (iSH on an iPad has no browser to call), open the address yourself."

  # ── Part 1: what this is, with a brew ──────────────────────────────
  explain "What we're building" \
"A desktop model of a motorcycle wiring loom, run by an Arduino Mega. It's a cheap stand-in for a motogadget mo.unit, the little box that replaces a custom bike's fuses, relays and flasher and lets you run the lot from push buttons. Everything here runs at 5V on the desk: LEDs for bulbs, a buzzer for the horn, a small motor for the starter. It's a teaching model, not a wiring guide for a real bike. (The README is also in day01/ if you'd rather read it offline.)"

  explain "How these lessons work" \
"Every step explains itself first. Commands are shown before anything runs: [r] runs it here, [m] means you type it yourself in another terminal, [s] skips it and [q] quits. Quitting tells you the --from N to come back to. --list shows every step, and --dry-run lets you read the whole lesson without running a thing."

  explain "On an iPad?" \
"You can read the whole lesson in iSH and do the two kit checks that come next. The tools, uploads and diagram steps need a computer, because iSH can't see USB devices and has no Homebrew. Press [s] at each command there, apart from 'Where the repo stands', which only needs git. Then do the rest at a computer: --list shows the step numbers and --from N starts at one."

  # ── Part 2: check the box ──────────────────────────────────────────
  manual "Check the Mega kit" \
"Tip the ELEGOO box out and tick these off. At least 10 push buttons. LEDs: 4 amber or yellow (indicators), 2 white (beams), 3 red (brake, rear light, fault), 1 green and 1 blue (tell-tales) and a spare for AUX2. A bag of resistors, including a 10k. A 1N4007 diode. The active buzzer (the one with a sticker on top). The small DC motor. The LCD1602 and a potentiometer. The breadboard power-supply module (MB102). The USB A-to-B cable. Anything short, jot it down in day01/NOTES.md. Nothing on that list is a showstopper: the firmware can latch a button, and any input can be faked from the console."

  manual "Check the extras" \
"The GeeekPi terminal-block breakout, the key switch (count its wires: two means a plain switch, more means it has a light in it too), the 8-channel relay board (find the JD-VCC jumper in the corner and leave it where it is for now) and the two PN532 NFC boards, one of which is a spare. Don't fit the breakout to the Mega yet. That's a Day 2 job."

  # ── Part 3: the tools ──────────────────────────────────────────────
  cmd "Is Homebrew there?" \
"arduino-cli comes from Homebrew. If this prints a version you're set. If not, install Homebrew from https://brew.sh first and come back with --from 7." \
"brew --version"

  cmd "Install arduino-cli" \
"arduino-cli is the Arduino IDE without the IDE: compile, upload and serial monitor, all from the terminal, which is what lets these lessons run the steps for you. If it's already installed this just says so." \
'command -v arduino-cli >/dev/null && echo "arduino-cli already installed: $(arduino-cli version)" || brew install arduino-cli'

  cmd "Update the board index" \
"Fetches the list of boards and cores arduino-cli knows about. Run it now and then, the same as brew update." \
"arduino-cli core update-index"

  cmd "Install the AVR core" \
"The Mega 2560 is an AVR chip, and the 'arduino:avr' core is the compiler and libraries for it. It's a download of a few hundred MB the first time. If it's already installed this just says so." \
"arduino-cli core list | grep -q '^arduino:avr' && echo 'AVR core already installed' || arduino-cli core install arduino:avr"

  cmd "Rosetta 2 (Apple Silicon Macs only)" \
"The AVR compiler in that core is built for Intel Macs. On an Apple Silicon Mac it needs Rosetta 2, Apple's translator, or every compile fails with 'bad CPU type in executable'. This checks first and only installs it if it's missing. Installing it means agreeing to Apple's Rosetta licence, which is what --agree-to-license does, so read that before you press [r]. It may ask for your password. If it says it needs admin rights, use [m] and run it yourself with sudo in front. On anything else it just says it isn't needed." \
'[ "$(uname -s) $(uname -m)" = "Darwin arm64" ] || { echo "Not an Apple Silicon Mac: Rosetta not needed"; exit 0; }; arch -x86_64 /usr/bin/true 2>/dev/null && echo "Rosetta 2 already installed" || softwareupdate --install-rosetta --agree-to-license'

  # ── Part 4: meet the board ─────────────────────────────────────────
  manual "Plug in the Mega" \
"Use the USB A-to-B cable from the kit (the square-ended one), with a USB-C adapter if your Mac needs it. The green ON LED should light. The orange L LED might already be blinking: boards often ship with Blink on them."

  cmd "Find the board" \
"Lists what's on USB, then shows which port lib/loom.sh will use. A genuine Mega shows up as /dev/cu.usbmodem-something. A clone with a CH340 USB chip shows as cu.usbserial or cu.wchusbserial instead, and that's fine too. On Linux it's /dev/ttyACM or ttyUSB. If it says 'No board found', try another cable: plenty of USB cables only carry power." \
'arduino-cli board list; echo; . lib/loom.sh && port="$(loom_port)" && echo "lib/loom.sh will use: $port"'

  explain "Ports and FQBNs" \
"arduino-cli needs two things to upload: where the board is (the port) and what it is (the FQBN, fully qualified board name). Ours is arduino:avr:mega:cpu=atmega2560: the arduino vendor, the avr core, the mega board, with the 2560 chip. lib/loom.sh remembers the FQBN and finds the port for you, so every upload in these lessons is one short line."

  explain "Why 90 flashes a minute" \
"The flasher sketch isn't the usual once-a-second Blink. UK and UNECE lighting rules want indicators flashing at 90 per minute, give or take 30, so the flasher runs at 90: 333 ms on, 333 ms off. Day 5's indicators will use the same timing. It also uses millis() rather than delay(), because from Day 3 the Mega has a whole loom to watch while it flashes."

  cmd "Upload the flasher" \
"Compiles day01/bench/flasher and uploads it to the Mega. The first compile takes a little while. The TX and RX LEDs flicker during the upload." \
". lib/loom.sh && loom_upload day01/bench/flasher"

  manual "Watch the L LED" \
"Count the flashes for 20 seconds. Around 30 is right, which is 90 a minute. That's your first indicator, a few days early."

  cmd "Upload hello" \
"Swaps the flasher for a sketch that talks: a hello banner, its uptime every 5 seconds, and it repeats back whatever you type." \
". lib/loom.sh && loom_upload day01/bench/hello"

  explain "Opening the serial port resets the board" \
"When something opens the Mega's serial port, the USB chip toggles a line called DTR, and the Mega restarts. That's why you get the hello banner every time you connect. Today it's harmless. From Day 3 it matters, because a restart throws away whatever state the loom was in (ignition on, engine running), so we'll keep one monitor open rather than connecting over and over."

  cmd "Talk to the Mega" \
"Press [r]: this only prints the serial-monitor command for your board, it doesn't open anything. Copy that command into a second terminal and run it there. Ctrl-C in that terminal leaves the monitor without stopping this lesson. Type something and press Enter, and the Mega should say it back." \
". lib/loom.sh && loom_monitor_cmd"

  # ── Part 5: draw the loom ──────────────────────────────────────────
  explain "Wiring diagrams as text" \
"Every day's wiring lives in docs/wiring/dayNN.yaml, a short text file listing only the parts and wires that day adds. WireViz, a free tool made for drawing cable harnesses, turns it into a diagram. The diagram for day N shows everything from Day 1 up to N, with that day's new parts in pale yellow, so over the series you watch the loom grow from 'Mega on USB' to the full harness. Because the source is text, git shows exactly what changed from one day to the next."

  cmd "Graphviz" \
"WireViz draws with Graphviz, which comes from Homebrew. If it's already installed this just says so." \
'command -v dot >/dev/null && echo "Graphviz already installed: $(dot -V 2>&1)" || brew install graphviz'

  cmd "Install WireViz" \
"Installs WireViz (pinned to 0.4.1) into a .venv folder in the repo, so it doesn't touch the rest of your Python. If it's already there this just says so." \
'[ -x .venv/bin/wireviz ] && echo "WireViz already installed: $(.venv/bin/wireviz --version | grep .)" || make venv'

  cmd "Draw today's loom" \
"Redraws every day's diagram and opens Day 1's. It's a short one today: the Mac, the USB cable and the Mega, all in yellow because it's all new." \
"make wiring && open docs/wiring/day01.svg"

  # ── Part 6: put it on GitHub ───────────────────────────────────────
  cmd "Where the repo stands" \
"What's changed locally and the last few commits." \
"git status --short && git log --oneline | head -5"

  cmd "Check you're logged in to GitHub" \
"The gh tool needs to be logged in to push. If it isn't, run 'gh auth login' with [m] and come back." \
"gh auth status"

  cmd "Check the GitHub repo" \
"The public repo was created while planning, so this just shows it and the local 'origin' remote. If you're on a fresh clone with no origin, add it with: git remote add origin https://github.com/abuxton/mc-loom-sim.git" \
"gh repo view abuxton/mc-loom-sim --json url,visibility --jq '.url + \"  (\" + .visibility + \")\"' && git remote get-url origin"

  cmd "Push and tag Day 1" \
"Pushes main and tags where Day 1 ends, so there's always a 'day-01' to come back to. It only runs from the main branch, so commit anything you want kept (like day01/NOTES.md) and switch to main first. Re-running it moves the tag to where you are now and re-publishes it. This publishes to the public repo, so it's your call." \
'[ "$(git branch --show-current)" = main ] || { echo "You are on $(git branch --show-current). Switch first: git switch main"; exit 1; }; git tag -f day-01 && git push -u origin main && git push -f origin day-01'

  explain "What's next" \
"Day 2 is the bench: the breakout board goes on, the MB102 power module comes out, and we make a 'battery' rail and an 'earth' rail. That's also where we find out why eight relays can't all run off the Mac's USB port. Leave the Mega plugged in if you like. It'll happily flash away in the meantime."
}

dn_main "$@"
