# mc-loom-sim: Foundation + Day 01 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up the repo skeleton and the shared lesson tooling, then build Day 01 ("Setup"). Day 01 is a do-nothing lesson that takes the owner from an unopened kit to a Mega that blinks at indicator speed and talks over serial.

**Architecture:** The lesson framework is `lib/do-nothing.sh`, copied from pihut-advent. Arduino helpers (`lib/loom.sh`) wrap `arduino-cli` for the Mega 2560. Day 01 adds two bench sketches, a `teach.sh` lesson and a README in the owner's voice. Shell behaviour is covered by plain-bash tests run with `make test`. Later days each get their own plan; the controller firmware starts on Day 03.

**Tech Stack:** bash 3.2 (macOS built-in), arduino-cli 1.x (Homebrew), Arduino AVR core (`arduino:avr`), C++/Arduino, GNU make, shellcheck.

**Spec:** `docs/superpowers/specs/2026-12-08-mc-loom-sim-design.md`

## Global Constraints

- Every teach script must run on macOS `/bin/bash` 3.2. No associative arrays, no `${var,,}`, no `mapfile`.
- Nothing runs unless the owner picks `[r]`. Firmware uploads, opening serial ports, `brew install`, `gh repo create` and `git push` are always `cmd` steps.
- Nothing on the desk goes above 5V. No step ever asks for a rail to be shorted.
- Board FQBN: `arduino:avr:mega:cpu=atmega2560`. Serial baud: `115200`.
- Licence: Unlicense. Repo: public `abuxton/mc-loom-sim`, already created (2026-12-08). Work is tracked as GitHub issues, with one milestone per day.
- Prose (READMEs, `explain`/`manual` text) is in the owner's voice: first person, British, warm and a little wry, with bold lead-ins. Sections: *What's on the bench today* / *The theory, with a brew* / *Building it* / *The code* / *Things that tripped me up* / *What's next* / *References*. End with `> 🤖 **AI co-author:** [Claude Code](https://claude.com/claude-code)`. Reference post: `abuxton/abuxton.github.io`, branch `gh-pages`, `_posts/2026-12-07-let-it-glow-pico-advent-day-4.md`.
- The README says plainly that this is a teaching model, not a wiring guide for a real bike and not road-legal advice.
- No motogadget branding or names in product names. Refer to "the mo.unit" only as the real-world unit being modelled.

## Review Focus

1. **No board plugged in**, or more than one. `loom_port` must fail with a clear message, not hand an empty port to `arduino-cli`. Tests are in Task 2.
2. **The Mega shows up as `usbserial`/`wchusbserial` (a CH340 clone), not `usbmodem`.** It must still be found. Test in Task 2.
3. **Ctrl-C in the serial monitor.** Run from a `[r]` step, Ctrl-C would kill teach.sh too. So the monitor step tells the owner to use `[m]` in a second terminal. Covered by the step wording in Task 4, and checked in the Task 4 dry-run.
4. **Re-running Day 01 on a machine that's already set up**, for example with arduino-cli and the AVR core already installed. The install steps must be safe to re-run and say "already installed" rather than fail. The commands are in Task 4.
5. **`gh` not logged in, or the clone has no `origin` remote** (e.g. a fresh machine). The lesson checks `gh auth status` and shows the repo before pushing, and says how to add `origin` if it's missing. Covered in Task 4.

---

## File structure

```
README.md                         project intro (owner's voice), day table, how to run lessons
LICENSE                           Unlicense text
.gitignore
Makefile                          `make test` (shell tests), `make lint` (shellcheck)
lib/do-nothing.sh                 framework, copied from pihut-advent; wording changes only
lib/loom.sh                       arduino-cli helpers: loom_port, loom_compile, loom_upload, loom_monitor_cmd
test/sh/assert.sh                 tiny assert helpers for shell tests
test/sh/test_do_nothing.sh        tests for lib/do-nothing.sh via a fixture lesson
test/sh/fixture_teach.sh          three-step fixture lesson used by the tests
test/sh/test_loom.sh              tests for lib/loom.sh with a stub arduino-cli
docs/wiring/pin-map.md            full pin map (copy of spec §7) — the single wiring reference
day01/README.md                   Day 01 lesson write-up (owner's voice)
day01/teach.sh                    Day 01 do-nothing lesson
day01/bench/flasher/flasher.ino   onboard LED at 90 flashes/min (UK indicator rate)
day01/bench/hello/hello.ino       serial banner + echo at 115200
```

---

### Task 1: Repo skeleton and the lesson framework

**Files:**
- Create: `LICENSE`, `.gitignore`, `Makefile`, `lib/do-nothing.sh`, `test/sh/assert.sh`, `test/sh/fixture_teach.sh`, `test/sh/test_do_nothing.sh`

**Interfaces:**
- Produces: `lib/do-nothing.sh` with the pihut-advent API unchanged: `explain TITLE TEXT`, `manual TITLE TEXT`, `cmd TITLE WHY COMMAND`, `guide URL`, `dn_main "$@"`, `DN_TITLE`, `DN_DESC`, and modes `--list/--dry-run/--step/--from N/--help`.
- Produces: `test/sh/assert.sh` with `assert_contains HAYSTACK NEEDLE MSG`, `assert_not_contains HAYSTACK NEEDLE MSG`, `assert_eq A B MSG`, `assert_file_absent PATH MSG`, `assert_file_present PATH MSG`, and `t_summary` (prints the pass/fail count, exits 1 on any failure).
- Produces: `make test` runs every `test/sh/test_*.sh` with `/bin/bash`. `make lint` runs `shellcheck -s bash` over `lib/*.sh day*/teach.sh test/sh/*.sh`.

- [ ] **Step 1: Copy the framework**

Fetch it unchanged:
`gh api repos/abuxton/pihut-advent/contents/lib/do-nothing.sh --jq .content | base64 -d > lib/do-nothing.sh`
Then make exactly these edits:
- the closing line's `🎄 All steps finished.` becomes `🏍️  All steps finished.`
- in `guide()`, the `cmd` title stays "Open today's guide", and the "why" text becomes: `"Today's README has the wiring tables and diagrams. Keep it open beside the terminal and use it alongside these steps."`

- [ ] **Step 2: Write the fixture lesson and the failing tests**

`test/sh/fixture_teach.sh` sources `lib/do-nothing.sh` relative to the repo root and defines `DN_TITLE="Fixture"`. `dn_steps` contains exactly:
- `explain "One" "Read me."`
- `manual "Two" "Do me."`
- `cmd "Three" "Touch a file." "touch \"$FIXTURE_OUT\""`

`test/sh/test_do_nothing.sh`, where each line is one assertion and `FIXTURE_OUT` is a fresh temp path for each case:
- `--list` output contains `  1. [explain]  One`, `  2. [manual]   Two` and `  3. [command]  Three`. Check the exact `printf "%3d. %-10s %s"` spacing.
- `--dry-run` output contains `(dry-run: not executed)`, and `FIXTURE_OUT` is absent afterwards.
- Stepped mode fed `printf '\n\nr\n'` on stdin leaves `FIXTURE_OUT` present, and the output contains `✔ done` and `All steps finished`.
- Stepped mode fed `printf '\n\ns\n'` leaves `FIXTURE_OUT` absent, and the output contains `skipped`.
- `--from 3 --dry-run` output does not contain `Step 1:`, and does contain `Step 3: Three`.
- `--from 9` exits with status 2, and stderr contains `--from must be between 1 and 3`.
- `--bogus` exits with status 2.

- [ ] **Step 3: Run the tests and see them fail**

Run: `make test`
Expected: FAIL, because `Makefile`/`assert.sh` don't exist yet, or the assertions fail.

- [ ] **Step 4: Add `assert.sh`, `Makefile`, `LICENSE` (Unlicense text) and `.gitignore`**

`.gitignore`: `.DS_Store`, `build/`, `*.hex`, `*.elf`, `.venv/`.

- [ ] **Step 5: Run the tests and lint, and see them pass**

Run: `make test && make lint`
Expected: every do-nothing assertion passes, and shellcheck reports nothing for `lib/do-nothing.sh` and `test/sh/*.sh`. If shellcheck flags code copied unchanged from upstream, add a `# shellcheck disable=SCxxxx` with a reason rather than rewriting the framework.

- [ ] **Step 6: Commit**

```bash
git add LICENSE .gitignore Makefile lib/do-nothing.sh test/sh
git commit -m "chore: repo skeleton and do-nothing lesson framework"
```

---

### Task 2: `lib/loom.sh`, the arduino-cli helpers

**Files:**
- Create: `lib/loom.sh`, `test/sh/test_loom.sh`

**Interfaces:**
- Consumes: `test/sh/assert.sh` (Task 1).
- Produces, all of them sourced (`. lib/loom.sh`) and safe to source more than once:
  - `LOOM_FQBN` (default `arduino:avr:mega:cpu=atmega2560`), `LOOM_BAUD` (default `115200`), and `LOOM_DEV_DIR` (default `/dev`, overridable for tests).
  - `loom_port`:
    - If `LOOM_PORT` is set, it echoes that and returns 0.
    - Otherwise it globs `$LOOM_DEV_DIR/cu.usbmodem*`, `cu.usbserial*` and `cu.wchusbserial*`.
    - Exactly one match: echo it, return 0.
    - No match: print to stderr `No board found. Is the Mega plugged in? (looked for cu.usbmodem*, cu.usbserial*, cu.wchusbserial* in $LOOM_DEV_DIR)` and return 1.
    - More than one: print to stderr `More than one board found:`, then the list, then `Pick one with: export LOOM_PORT=/dev/cu.…` and return 1.
  - `loom_compile SKETCH_DIR` runs `arduino-cli compile --fqbn "$LOOM_FQBN" "$SKETCH_DIR"`.
  - `loom_upload SKETCH_DIR` resolves the port with `loom_port` (returning 1 if that fails, without calling arduino-cli), then runs `loom_compile`, then `arduino-cli upload -p "$port" --fqbn "$LOOM_FQBN" "$SKETCH_DIR"`.
  - `loom_monitor_cmd` echoes the monitor command, `arduino-cli monitor -p <port> --config baudrate=$LOOM_BAUD`, so a lesson can show it for the owner to type in a second terminal. It returns 1, with the same message, if there's no port.

- [ ] **Step 1: Write the failing tests**

Each case runs in a subshell. `LOOM_DEV_DIR` is a temp dir with fake device files, and `PATH` starts with a temp dir holding a stub `arduino-cli` that appends `"$*"` to `$STUB_LOG`.
- No devices → `loom_port` exits 1, and stderr contains `No board found`.
- One `cu.usbmodem1101` → `loom_port` prints `$LOOM_DEV_DIR/cu.usbmodem1101`.
- One `cu.wchusbserial1420` → found (the CH340 clone case).
- Both `cu.usbmodem1101` and `cu.usbserial-1` → exits 1, and stderr contains `More than one board found` and `export LOOM_PORT=`.
- `LOOM_PORT=/dev/cu.x` with no devices → prints `/dev/cu.x`.
- `loom_upload day01/bench/flasher` with one device → `STUB_LOG` line 1 is `compile --fqbn arduino:avr:mega:cpu=atmega2560 day01/bench/flasher`, and line 2 is `upload -p $LOOM_DEV_DIR/cu.usbmodem1101 --fqbn arduino:avr:mega:cpu=atmega2560 day01/bench/flasher`.
- `loom_upload` with no devices → exits 1, and `STUB_LOG` is empty or absent.
- `loom_monitor_cmd` with one device → prints `arduino-cli monitor -p $LOOM_DEV_DIR/cu.usbmodem1101 --config baudrate=115200`.

- [ ] **Step 2: Run them and see them fail**

Run: `make test`
Expected: the `test_loom.sh` cases FAIL, because `lib/loom.sh` doesn't exist.

- [ ] **Step 3: Implement `lib/loom.sh` to the interface above**

Glob with `for f in "$LOOM_DEV_DIR"/cu.usbmodem* …; do [ -e "$f" ] && …` (bash 3.2: no `nullglob` reliance). Use `${VAR:-default}` for the defaults so the owner can override them.

- [ ] **Step 4: Run tests and lint**

Run: `make test && make lint`
Expected: all PASS, and shellcheck is clean.

- [ ] **Step 5: Commit**

```bash
git add lib/loom.sh test/sh/test_loom.sh
git commit -m "feat: arduino-cli helpers for the Mega (port detection, compile, upload)"
```

---

### Task 3: Day 01 bench sketches

**Files:**
- Create: `day01/bench/flasher/flasher.ino`, `day01/bench/hello/hello.ino`

**Interfaces:**
- Produces: two standalone sketches, each a folder named after its `.ino`, so `arduino-cli` accepts them.

- [ ] **Step 1: Write `flasher.ino`**

It flashes `LED_BUILTIN` (D13, the "L" LED) at **90 flashes per minute, 50% duty**: 333 ms on, 333 ms off. It uses `millis()`, not `delay()`, even on Day 1, so the pattern the controller will use is introduced from the start. The constants are `const unsigned long FLASH_HALF_PERIOD_MS = 333;` and a comment: `// 90 flashes a minute: the middle of the UK/UNECE indicator range (60–120). Your indicators on Day 05 will use this.`

- [ ] **Step 2: Write `hello.ino`**

At 115200 baud:
- On boot it prints exactly these lines:
  - `mc-loom-sim day 1: hello from the Mega`
  - `board: ATmega2560 @ <F_CPU/1000000> MHz`
  - `type something and press Enter`
- It prints `uptime <seconds>s` every 5 s.
- It echoes each received line as `you said: <line>`. Lines end at `\n`, `\r` is ignored and the buffer holds 64 chars. Longer input is truncated, not overflowed.
- It uses no `String` class: a char buffer and an index.

- [ ] **Step 3: Verify that both compile**

Run: `arduino-cli core list | grep -q 'arduino:avr' && { . lib/loom.sh; loom_compile day01/bench/flasher && loom_compile day01/bench/hello; }`
Expected: both report `Sketch uses … bytes`. If `arduino:avr` isn't installed, **don't install it.** The owner does that in the Day 01 lesson. Record "compile not verified: AVR core not installed yet" in the commit body and in the hand-off.

- [ ] **Step 4: Commit**

```bash
git add day01/bench
git commit -m "feat(day01): flasher and hello bench sketches"
```

---

### Task 4: Day 01 lesson (`teach.sh`)

**Files:**
- Create: `day01/teach.sh` (mode 755)

**Interfaces:**
- Consumes: `lib/do-nothing.sh` (Task 1), `lib/loom.sh` (Task 2), and the sketches from Task 3.
- Header as in pihut-advent: `cd "$(dirname "$0")/.." || exit 1`, then `. lib/do-nothing.sh` and `. lib/loom.sh`.
- `DN_TITLE="Day 1 – Setup: from a box of bits to a blinking Mega"`, plus a one-paragraph `DN_DESC` in the owner's voice.
- `cmd` steps that need the helpers call them as `. lib/loom.sh && loom_upload day01/bench/flasher`, because the command runs in a fresh `bash -c`.

- [ ] **Step 1: Write `dn_steps` with exactly these steps, in this order**

Text is in the owner's voice; one idea per `explain`.

| # | Kind | Title | Command / content |
|---|---|---|---|
| 1 | cmd (`guide`) | Open today's guide | `guide "https://github.com/abuxton/mc-loom-sim/blob/main/day01/README.md"`. The README also exists locally, which the explain text mentions. |
| 2 | explain | What we're building | a stand-in for a mo.unit body-control box at 5V; a teaching model, not a wiring guide |
| 3 | explain | How these lessons work | keys r/m/s/q, `--list`, `--dry-run`, `--from N` |
| 4 | manual | Check the Mega kit | tick off the spec §3a list: buttons ≥10, LEDs by colour, resistors, 10 kΩ, 1N4007, active buzzer, DC motor, LCD1602, pot, MB102 power module, USB A-B cable. Note anything short in `day01/NOTES.md` (the owner makes it). |
| 5 | manual | Check the extras | GeeekPi breakout HAT, key switch (count its wires), 8-channel relay board (find the JD-VCC jumper and leave it in for now), PN532 ×2. Don't fit the HAT yet. |
| 6 | cmd | Is Homebrew there? | `brew --version` |
| 7 | cmd | Install arduino-cli | `command -v arduino-cli >/dev/null && echo "arduino-cli already installed: $(arduino-cli version)" \|\| brew install arduino-cli` |
| 8 | cmd | Update the board index | `arduino-cli core update-index` |
| 9 | cmd | Install the AVR core | `arduino-cli core list \| grep -q '^arduino:avr' && echo "AVR core already installed" \|\| arduino-cli core install arduino:avr` |
| 10 | manual | Plug in the Mega | USB A-B cable (USB-C adapter if needed); the green ON LED lights and L may already blink |
| 11 | cmd | Find the board | `arduino-cli board list; echo; . lib/loom.sh && echo "lib/loom.sh will use: $(loom_port)"`. Explain text: expect `/dev/cu.usbmodem…`; a clone may show `usbserial`/`wchusbserial`. |
| 12 | explain | Ports and FQBNs | what `arduino:avr:mega:cpu=atmega2560` means, and that `lib/loom.sh` finds the port so each command stays short |
| 13 | explain | Why 90 flashes a minute | UK/UNECE indicators flash at 90 ± 30 per minute, so the Day 1 blink is already at indicator speed |
| 14 | cmd | Upload the flasher | `. lib/loom.sh && loom_upload day01/bench/flasher` |
| 15 | manual | Watch the L LED | count the flashes for 20 seconds: about 30 is right |
| 16 | cmd | Upload hello | `. lib/loom.sh && loom_upload day01/bench/hello` |
| 17 | explain | Opening the serial port resets the board | DTR: the Mega restarts whenever a monitor connects, which is why the banner appears each time. It matters later: from Day 3 the controller's state would be lost. |
| 18 | cmd | Talk to the Mega | `. lib/loom.sh && loom_monitor_cmd`. The why text: "This prints the monitor command. Use [m] and run it in a **second terminal**: Ctrl-C there leaves the monitor without stopping this lesson. Type something and press Enter." |
| 19 | cmd | Where the repo stands | `git status --short && git log --oneline \| head -5` |
| 20 | cmd | Check you're logged in to GitHub | `gh auth status` |
| 21 | cmd | Check the GitHub repo | `gh repo view abuxton/mc-loom-sim --json url,visibility --jq '.url + "  (" + .visibility + ")"' && git remote get-url origin`. The why text says the repo was created while planning, and that a clone with no `origin` adds it with `git remote add origin https://github.com/abuxton/mc-loom-sim.git`. |
| 22 | cmd | Push and tag Day 1 | `git tag -f day-01 && git push -u origin main && git push origin day-01` |
| 23 | explain | What's next | Day 2: the bench, the MB102 power module, the "battery" and "earth" rails, and why the relays can't run off USB |

- [ ] **Step 2: Verify the listing and the dry run**

Run: `/bin/bash day01/teach.sh --list | tail -n +2 | wc -l` → Expected: `23`.
Run: `/bin/bash day01/teach.sh --dry-run >/dev/null; echo $?` → Expected: `0`.
Run: `/bin/bash day01/teach.sh --dry-run | grep -c '(dry-run: not executed)'` → Expected: the number of `cmd` steps, which is 13 (steps 1, 6–9, 11, 14, 16, 18–22).
Run: `/bin/bash day01/teach.sh --dry-run | grep -A3 'Talk to the Mega' | grep -q 'second terminal'` → Expected: exit 0.

- [ ] **Step 3: Lint**

Run: `make lint`
Expected: clean.

- [ ] **Step 4: Commit**

```bash
git add day01/teach.sh
git commit -m "feat(day01): do-nothing setup lesson"
```

---

### Task 5: READMEs and the pin map

**Files:**
- Create: `README.md`, `day01/README.md`, `docs/wiring/pin-map.md`

**Interfaces:**
- Consumes: the spec §2, §3, §3a, §6, §7 and §8, and the Day 01 lesson from Task 4.

- [ ] **Step 1: Write `docs/wiring/pin-map.md`**

The spec §7 table, verbatim, under a one-line intro. It's the single reference that later days link to.

- [ ] **Step 2: Write `README.md`** (owner's voice, modelled on the pihut-advent README)

It contains:
- a two-paragraph intro: what it is, and the mo.unit it stands in for
- a **teaching-model disclaimer** (not a wiring guide, not road-legal advice, everything at 5V)
- a hardware table (spec §3)
- a day table (spec §8), with Day 1 linked and the rest plain text
- a "How to follow along" block with the five `teach.sh` invocations (`--help`, `--list`, `--dry-run`, plain, `--from 5`)
- `make test` for the shell tests
- references: the mo.unit manual URL, `arduino-cli` docs, Dan Slimmon's post, pihut-advent
- the AI co-author line

- [ ] **Step 3: Write `day01/README.md`** (owner's voice, using the section skeleton in Global Constraints)

It covers:
- the kit check list
- the install commands
- the board-port explanation
- why the flasher runs at 90/min (UK rule, with the caveat that the figure should be checked against RVLR 1989 / UNECE R6 before quoting)
- the DTR reset
- how to run the lesson

*Things that tripped me up* is a placeholder line, `_To fill in after doing the day._`, because the owner writes that part from experience.

- [ ] **Step 4: Check the links**

Run: `grep -o '](\([^)]*\))' README.md day01/README.md | grep -v http`
Expected: every relative link points at a file that exists. Check each with `ls`.

- [ ] **Step 5: Commit**

```bash
git add README.md day01/README.md docs/wiring/pin-map.md
git commit -m "docs: project README, Day 01 write-up and pin map"
```

---

### Task 6: Cumulative WireViz wiring diagrams

Owner's request (2026-12-08): each day's wiring is a WireViz YAML file that holds only that day's additions. The rendered diagram shows everything up to and including that day, with the day's new parts highlighted.

**Files:**
- Create: `tools/wiring.py`, `test/py/test_wiring.py`, `requirements-wiring.txt`, `docs/wiring/day01.yaml`, rendered `docs/wiring/day01.svg` and `docs/wiring/day01.png`
- Modify: `Makefile`, `day01/teach.sh`, `test/sh/test_day01.sh`, `day01/README.md`, `README.md`, `docs/wiring/pin-map.md`

**Interfaces:**
- Produces: `tools/wiring.py`
  - `HIGHLIGHT = "#FFFFAA"`
  - `merge_days(days: list[dict]) -> dict`
    - `days` is day 1..N, each already parsed from YAML. Returns one WireViz document.
    - Connectors/cables new on day N get `bgcolor: HIGHLIGHT`. Earlier ones carry no `bgcolor`.
    - A connector defined again on a later day gets the new `pinlabels` appended, skipping labels it already has. Other keys keep their first value.
    - A cable defined again → `ValueError("cable <name> is defined on day <a> and day <b>")`.
    - `connections` are concatenated in day order. Top-level `options`/`metadata` come from the first day that sets them.
    - The input dicts are never changed.
  - CLI: `python tools/wiring.py [--day N]`
    - Finds `docs/wiring/dayNN.yaml` and sorts them by number.
    - For each day (or only N), it writes the merged YAML to a temp file and runs `wireviz -f sp -o docs/wiring -O dayNN <tmp>`.
    - It needs PyYAML and wireviz, from `.venv`.
- Produces: `make venv` creates `.venv` from `requirements-wiring.txt` (`wireviz==0.4.1`), and `make wiring` runs the CLI with `.venv/bin/python`. `make test` also runs `python3 -I -m unittest discover -s test/py`, which needs only the standard library.

- [ ] **Step 1: Failing tests** in `test/py/test_wiring.py`:
  - day 1 only → every connector and cable has `bgcolor == HIGHLIGHT`
  - days 1–2 → day 1 parts have no `bgcolor`, day 2 parts do
  - connections from both days, in order
  - a connector extended on day 2 → `pinlabels == day1 + new`, with no duplicates
  - a cable redefined → `ValueError` naming both days
  - the inputs are unchanged afterwards
- [ ] **Step 2:** `make test` → the py tests FAIL (no module).
- [ ] **Step 3:** Implement `merge_days` and the CLI.
- [ ] **Step 4:** `make test` → PASS.
- [ ] **Step 5:** `docs/wiring/day01.yaml`: `Mac` (USB-C, pinlabels VBUS/D+/D-/GND), `USB` cable (4 wires RD/GN/WH/BK, "USB A-B (+ USB-C adapter)"), `Mega` (Arduino Mega 2560, USB-B, same pinlabels). Mac→USB→Mega pins 1–4. Run `make venv && make wiring` → `docs/wiring/day01.svg` and `.png` exist. Look at the PNG.
- [ ] **Step 6:** Day 1 lesson, RED then GREEN.
  - `test_day01.sh` expects **28 steps / 17 cmd**, and a "Draw today's loom" step whose command contains `make wiring`.
  - Add four steps after "Talk to the Mega":
    - explain "Wiring diagrams as text"
    - cmd "Graphviz": `command -v dot >/dev/null && echo "Graphviz already installed: $(dot -V 2>&1)" || brew install graphviz`
    - cmd "WireViz": `[ -x .venv/bin/wireviz ] && echo "WireViz already installed: $(.venv/bin/wireviz --version | grep .)" || make venv`
    - cmd "Draw today's loom": `make wiring && open docs/wiring/day01.svg`
- [ ] **Step 7:** Docs.
  - `day01/README.md` *Building it* embeds `../docs/wiring/day01.svg`, and *The theory* gets a WireViz paragraph.
  - `README.md` gets a "Wiring diagrams" section.
  - `pin-map.md` links the diagrams.
- [ ] **Step 8:** `make test && make lint`, then commit (`Refs #20`).

---

## After this plan

- The owner runs `./day01/teach.sh`. Their notes from the day feed the Day 01 blog draft (`blog/`), which is written *after* the day so that *Things that tripped me up* is true.
- Next plan: Day 02 (bench, power and earth), written when the owner is ready for it.
