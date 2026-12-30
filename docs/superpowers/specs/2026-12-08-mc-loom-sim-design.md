# mc-loom-sim — design

Date: 2026-12-08
Status: draft, awaiting approval (builder check done)

## 1. Intent

A desktop model of a motorcycle wiring loom, run by an Arduino Mega 2560. It works like a **motogadget mo.unit**: a body-control box that replaces a bike's fuses, relays and flasher unit, and that you drive with handlebar push buttons. The real mo.unit costs hundreds of pounds and switches 12V bike loads. This one switches LEDs, a buzzer and a small motor at 5V on the desk.

**Why:** mainly for the fun of building it. It's also a way to understand how a bike's electrics hang together, and to **practise fault finding** later on. It's a cheap teaching stand-in for a mo.unit.

**How it's delivered:** it's built over a number of sessions ("days"). Each day adds one part of the loom. Every day is guided by a **do-nothing script** (`dayNN/teach.sh`), in the style of Dan Slimmon's post and the owner's existing repo `github.com/abuxton/pihut-advent`. Each step explains itself and shows the exact command, and nothing runs unless the owner chooses it. The owner assembles the hardware and runs the code themselves.

Reference behaviour comes from the *mo.unit blue / basic Instruction Manual V3.1* (motogadget, 2024). It's available at https://manuals.motogadget.com/mo-unit/en/.

### Who writes what, and when
- **Claude writes each day's code** (bench sketch, firmware module, host tests, teach.sh and README). The lesson walks the owner through it: what the module does, the motorcycle reason, and the key lines. Then the owner wires it up, compiles, uploads and tests.
- **One day at a time, as the owner reaches it.** Nothing is written ahead. Each day can take in what the bench showed the day before, so the day plan in §8 is a route, not a contract.
- **Voice:** READMEs and teach-step text are written in the owner's own voice. That's the style of their blog at `abuxton/abuxton.github.io` (gh-pages, `_posts/2026-12-07-let-it-glow-pico-advent-day-4.md`):
  - first person, British, warm and a little wry ("with a brew", "put the kettle on")
  - plain explanations with bold lead-ins
  - short sections, the same each day: *What's on the bench today* / *The theory, with a brew* / *Building it* / *The code* / *Things that tripped me up* / *What's next* / *References*
  - honest about what was guessed or couldn't be checked
  - ends with the `🤖 AI co-author: Claude Code` line
- Each day also gets a **draft blog post** in `blog/` (Jekyll front matter, same structure). The owner copies it to their blog repo themselves. Nothing is posted for them.

## 2. Goals, non-goals, anti-goals

### Goals
- A single, growing Arduino firmware (the "loom controller") whose behaviour follows the mo.unit:
  - push-button handlebar controls
  - ignition lock input
  - switched outputs, with status shown for each circuit
  - flasher, hazards, beam logic, brake light, horn
  - starter with interlocks, and kill
  - simulated "electronic fuses" and lamp-failure detection
- Behaviour that respects UK road-lighting rules where they apply (§6). Anything the mo.unit offers that wouldn't be road-legal in the UK is marked as a demo feature.
- A day-by-day path: `dayNN/README.md` plus `dayNN/teach.sh`, using `lib/do-nothing.sh` copied from do-nothing-scripting-template.
- Fault-finding practice: faults can be injected on purpose (by software, or by pulling a wire), then diagnosed from the LCD, the relay LEDs and a serial console.
- The keyed ignition is replaced by an RFID/NFC key on a later day. This mirrors motogadget's mo.lock feeding the mo.unit's LOCK input.
- It stays readable for someone learning. The code is plain C++/Arduino with comments that explain the motorcycle reason, not just the code.

### Non-goals (for this project)
- **No 12V side.** Everything runs at 5V. A real 12V side, with a 12V supply, fuse block and real bulbs switched by the relays, is a possible future project. It is not designed here.
- No Bluetooth/phone app, keyless-go by phone, odometer, speed sensor, distance-based indicator cancelling or ride logging **in the core days (01–14)**. A phone proximity key comes back as an optional extension (§8a, Ext D).
- No LIN bus or mo.button single-wire handlebar bus.
- No dimming of headlamps (parking light by dimming low beam, indicators as position lights, mo.wave). Relays can't dim. These may be added later on directly driven LEDs, but they're out of scope.
- Copying motogadget's look, branding or exact menu UI is out of scope. This is an original teaching model of how such a unit behaves.

### Anti-goals (it would be a failure if…)
- A teach script runs anything without the owner choosing `[r]`. Uploading firmware and opening serial ports are always explicit steps.
- Any step asks the owner to short a power rail, or to put more than 5V on any rail or pin. (The 9V adaptor goes into the MB102's barrel socket and no further.) Short circuits are only ever simulated in software.
- The firmware becomes too clever to follow. A learner should be able to read one module and see "this is the flasher".
- The model claims to be road-legal or a wiring guide for a real bike. The README says plainly that it's a teaching model.

## 3. Hardware (what the owner has)

| Item | Role in the model |
|---|---|
| ELEGOO Mega 2560 R3 "Most Complete Ultimate Starter Kit" | Mega 2560 = the mo.unit. Kit parts used: breadboards, push buttons, LEDs (red, amber/yellow, green, blue, white), resistors, active buzzer (horn), small DC motor + fan blade (starter), 1N4007 diodes, potentiometer, LCD1602 (parallel), breadboard power-supply module (MB102), RC522 RFID reader + card/fob, and possibly an MPU-6050/GY-521 (alarm). **The exact contents are checked on Day 1 against the list in §3a.** |
| GeeekPi Mega 2560 terminal-block breakout HAT | Screw terminals on every Mega pin. It plays the part of the mo.unit's terminal blocks, so the "loom" is wired with real cable runs. |
| Gebildet 12mm metal key switch (on/off, latching, prewired) | Ignition lock → LOCK input. |
| ELEGOO 8-channel 5V relay module (optocoupler) | The eight switched power circuits (see the pin map). |
| Aideepen PN532 NFC/RFID module V3 (×2) | RFID/NFC key, replacing the key switch on the RFID day (I2C mode). |
| Jumper wires (M-M, M-F, F-F), pre-wired LEDs | Loom wiring and lamps. |
| Waveshare ESP32-S3-Touch-LCD-1.28 (round touch LCD, QMI8658 IMU, CNC metal case) | Extensions only (§8a): round TFT dash and tip-over sensor. **3.3V logic.** |
| Arduino Nano ESP32 (ABX00083) | Extensions only (§8a): first bus node, phone proximity key, wireless dash bridge. **3.3V logic.** |

### 3a. Parts the design assumes (checked on Day 1)
- About 10 momentary push buttons: TURN_L, TURN_R, LIGHT, START, HORN, KILL, BRAKE front, BRAKE rear, STAND, AUX2.
- LEDs:
  - amber ×4: front and rear on each side, wired in parallel per side
  - white ×2: low beam and high beam
  - red ×2: brake and rear light
  - green ×1: indicator tell-tale
  - blue ×1: high-beam tell-tale
  - red ×1: fault tell-tale
  - one more for AUX2
- Resistors, a 10 kΩ pull-down, a 1N4007, the active buzzer, the DC motor, the LCD1602 and a pot.
- **If something is short:** KILL and STAND default to *momentary buttons that the firmware latches* (press = toggle). A real latching switch can replace either later with `set kill_type switch` / `set stand_type switch`. Any input with no part can still be driven from the console with `press`/`release`.
- There are two PN532 boards in the pack, so one is a spare. The kit's RC522 is an optional alternative on the RFID day.

### Power (constraint)
- The Mega runs from the Mac's USB port (500 mA).
- The relay coils draw about 70–80 mA each, and five or more can be on at once (ignition + low beam + indicator + brake + horn). So the **relay coils must not be powered from the Mega's 5V pin.** Instead, the relay board's `JD-VCC` comes from the MB102 breadboard power module, fed by the kit's 9V 1A adaptor through its barrel socket (6.5–9V, centre positive, 700 mA out at most). *Corrected 2026-12-26: this said a USB charger, but the module's datasheet says its USB socket is an output only.* The `JD-VCC`/`VCC` jumper is removed. `VCC` (opto side) comes from the Mega's 5V, and the grounds are joined.
- **Two supply rails, as on a real bike:**
  - **BATT (permanent live):** the MB102's 5V rail. It feeds the relay commons for TURN_L, TURN_R and STARTER, and the IGN relay's common. Indicators sit on the permanent feed because hazards must work with the ignition off. The starter is fed straight from the battery, as through a real starter solenoid.
  - **IGN (switched live):** the IGN relay's normally-open contact. It feeds the relay commons for LOW, HIGH, BRAKE and HORN.
  - So a dead IGN relay or a pulled IGN wire kills all the switched circuits at once. That's a classic fault, and a Day 11 drill.
  - Loads are wired between a relay's NO contact and earth (GND), like real loads between the battery and the frame.
- The starter motor gets a flyback diode (1N4007) across it.

## 4. Approaches considered

1. **One firmware that grows each day (chosen).** A single `firmware/loom` sketch gains one module per day. Each day also has a tiny standalone bench-test sketch that proves the day's wiring before the part goes into the controller. Each finished day is tagged in git (`day-04`, …).
   - **Chosen because:** the mo.unit's functions depend on each other. Indicators need ignition. The starter needs the stand up and kill off. Low beam comes on after start. Fault practice needs the whole system running. One firmware models that honestly, and the git tags keep every day recoverable.
2. **A standalone sketch per day, merged at the end.** Rejected. Nothing works together until the end, and the merge day becomes a big rewrite.
3. **Arduino IDE, upload by clicking.** Rejected. The do-nothing scripts couldn't run any step, only describe clicks.

Tooling (Claude's call, accepted with approach 1): **`arduino-cli`**, installed with Homebrew, so every compile, upload and monitor is a runnable `cmd` step.

## 5. Behaviour (what the controller does)

### Conventions (as on the mo.unit)
- **Inputs switch to earth (GND)** and use `INPUT_PULLUP`. Pressed or on = LOW.
  - **LOCK is the exception.** On the mo.unit it's fed +12V by the ignition lock, so here the key switch feeds +5V into the LOCK pin, with a 10 kΩ pull-down. This teaches the real difference.
- **Outputs switch the positive side.** Each load is wired between the switched supply and earth.
- **Relay inputs are active LOW.** The firmware sets every relay pin HIGH (off) as its very first action in `setup()`, so nothing clicks on at power-up. A teach step explains why.

### States
`OFF` (key off) → `IGNITION_ON` (key on, engine not running) → `CRANKING` (start held) → `RUNNING` (simulated engine, see Starter) → back to `IGNITION_ON` on kill or stall, and to `OFF` with the key.

### Functions, by day (details in §8)
- **Ignition (LOCK → IGN relay):**
  - Key on → the IGN relay powers the switched rail, and the LCD shows "power on".
  - Key off → every output off except the hazards, if active (see below).
  - The ignition module reads an abstract *lock source* rather than the pin directly, so Day 12 can swap the key for RFID without touching anything else.
- **Indicators:** handlebar layout = mo.unit configuration A, five push buttons (left, right, light, start, horn).
  - A press switches that side on. Pressing the same side again switches it off, and pressing the other side switches over.
  - Press lengths (Day 04 event model):
    - **tap** < 250 ms = lane change, 3 flashes (only with auto-cancel on; otherwise a tap counts as a press)
    - **press** 250–1000 ms = on, with auto-cancel
    - **hold** ≥ 1000 ms = on, no auto-cancel (as on the mo.unit)
  - The flasher is a non-blocking timer in the firmware, not a delay.
  - Auto-cancel after a configurable time (off / 10 / 20 / 30 s, default 20 s). Brake on pauses the countdown, and brake off restarts it, as on the mo.unit.
  - A short press with auto-cancel on gives a lane-change: 3 flashes.
  - A green tell-tale LED flashes in step.
- **Hazards:** hold left and right together for 2 s. They stay on with the ignition off, and both sides flash in phase. The same two-second hold turns them off. *Added 2026-12-29: starting them needs the ignition on, stopping them doesn't. The mo.unit manual doesn't say how they're turned off.*
- **Lights:**
  - `lights_mode` (EEPROM):
    - `after_start` (default, UK AHO): lights off at ignition on, low beam on when the engine reaches `RUNNING`
    - `with_ignition`: low beam on with the key
    - `manual`: only the light button
  - At `IGNITION_ON` the light button can always switch low beam on by hand.
  - After a kill or stall the lights stay as they were. They go off only with the ignition.
  - The light button:
    - High beam **flashes for as long as the button is down**, starting on press-down.
    - On release, what happens depends on how long it was held:
      - < 250 ms: it was a flash, so nothing more happens
      - 250 ms – 2 s: toggles low/high
      - ≥ 2 s: lights off, and the next press brings low beam back
  - Blue high-beam tell-tale.
  - Rear light (AUX1) is on whenever low or high beam is on.
  - Low/high beam drop out during cranking (load shedding, as the mo.unit does to save battery for the starter). They come back when cranking ends, whether or not it started.
- **Brake:** two buttons (front lever, rear pedal) wired **in parallel** into one BRAKE input, which teaches parallel switches. The brake lamp is steady by default. The mo.unit flash patterns are available as demo modes, marked not UK-legal (§6).
- **Horn:** the horn button drives the horn relay → active buzzer, steady tone, only with ignition on.
- **Starter:**
  - Start held → STARTER relay → motor spins.
  - Allowed only if ignition is on, kill is off and the side stand is up.
  - After start has been held for 1.5 s the engine counts as `RUNNING`, and releasing start keeps it running (there's no real engine, so the controller simulates one).
  - Pressing start while `RUNNING` does nothing.
  - A blocked start shows the reason on the LCD ("STAND DOWN", "KILL ON").
- **Kill:**
  - KILL active → engine stops (`RUNNING` → `IGNITION_ON`) and starting is blocked until KILL is released.
  - In `RUNNING`, a **double-click** on start (two presses within 400 ms) also stops the engine. There's no latch: a normal start (hold start, crank 1.5 s) restarts it.
  - A single press of start in `RUNNING` does nothing.
- **Side stand:** a switch on STAND. Stand down while `RUNNING` → engine cut, which is the usual bike safety rule.
- **RFID key (Day 12):**
  - The key switch's wire is unplugged from LOCK.
  - The lock source becomes the PN532 (I2C). Tapping an enrolled tag toggles ignition, as on motogadget's RFID lock. An unknown tag flashes the fault tell-tale and shows `UNKNOWN KEY`.
  - `set lock key|rfid` switches back to the key, which stays as the fallback.
- **AUX2:** a spare output, toggled by the AUX2 button. It's a "heated grips" stand-in for later exercises. The AUX1 input is reserved.

### Status and diagnostics
- **Relay board LEDs:** these show each relay's coil state. This is the mo.unit's "LED on = output powered".
- **LCD1602:**
  - Line 1: state (`OFF / IGN / CRANK / RUN`) and active functions (`<` `>` `H` `HB`).
  - Line 2: the most recent fault or message, e.g. `F: TURN-L LAMP`, `F: BRAKE SHORT`, `NO START: STAND`.
- **Serial console** (115200 baud, line-based, one command per line):
  - `help`, `status` (every input, output, state and fault in a fixed, readable format)
  - `press <input>` / `release <input>` (simulate a handlebar input with no wiring). `press <input> <ms>` lets go by itself, so a tap can be typed too
  - `set <option> <value>` and `get`, with options kept in EEPROM: `cancel`, `brake_mode`, `lights_mode`
  - `fault <circuit> open|short|clear`, `faults`, `fault clear all`
  - `version`
- **Electronic fuses (simulated):** `fault <circuit> short` makes the controller act as the mo.unit does. That circuit is shut down, its LCD entry shows SHORT, and it stays off while the fault is present. It recovers automatically once the fault is cleared.
- **Lamp-out detection (real, not simulated):** each monitored load LED's current-limiting resistor sits on the **earth side**. Its top node goes to an analog input, so the controller can measure load current, much like the mo.unit measures each circuit.
  - Output on but ~0 V there → **lamp open**: a pulled wire or missing LED.
  - A failed indicator lamp doubles that side's flash rate (as the mo.unit and the UK rules do) and shows on the LCD.
  - This means a physically pulled jumper is a real, detectable fault.
  - There's a calibration step (console `calibrate`) that records each load's normal reading, as the mo.unit does on leaving setup.

## 6. UK rules modelled (teaching targets, not legal advice)

Drawn from the Road Vehicles Lighting Regulations 1989, the Construction & Use Regulations 1986 (horn), and the UNECE Regulations 53 (motorcycle lighting installation) and 6 (indicators) that UK type approval uses. **The builder should check each figure against the source before quoting it in a README.**

- Direction indicators: amber, **90 ± 30 flashes per minute** (default 1.5 Hz, 50% on), with a tell-tale. A lamp failure must be shown, here by doubling the flash rate.
- Hazard warning: all indicators flashing in phase, working with the ignition off.
- Stop lamp: red, lit by **either** brake, **steady**. Flashing brake-light patterns are **not UK road-legal**, so they're demo modes only. The exception is an emergency-stop signal, which isn't modelled.
- Headlamp: post-2003 motorcycles have dipped beam on automatically with the engine running. That's the default here (low beam after start).
- Rear position lamp and number-plate lamp: lit whenever the front position or dipped lamp is lit. In the model that's one "rear light" LED on AUX1.
- High-beam tell-tale: blue.
- Horn: a continuous, uniform sound, so not two-tone or a siren.

## 7. Pin map (initial; the builder may adjust, but only in `pins.h`)

| Function | Mega pin | Notes |
|---|---|---|
| LOCK (key / RFID) | D22 | active HIGH, 10 kΩ pull-down; key switch feeds 5V |
| TURN_L, TURN_R | D23, D24 | push buttons to GND |
| LIGHT | D25 | |
| START | D26 | |
| HORN | D27 | |
| KILL | D28 | latching switch or button, configurable N/O |
| BRAKE (front ∥ rear) | D29 | two buttons in parallel |
| STAND | D30 | switch; "down" = closed to GND |
| AUX1_IN, AUX2_IN | D31, D32 | |
| Relay IN1–IN8 | D40–D47 | IGN, STARTER, LOW, HIGH, TURN_L, TURN_R, BRAKE, HORN; active LOW |
| Rear light (AUX1 out) | D5 | direct LED (PWM-capable for later) |
| AUX2 out | D6 | direct LED |
| Tell-tales: indicator (green), high beam (blue), "fault" (red) | D7, D8, D9 | direct LEDs |
| LCD RS, E, D4–D7 | D34, D35, D36–D39 | 4-bit mode, contrast pot |
| Lamp sense: LOW, HIGH, TURN_L, TURN_R, BRAKE, REAR | A0–A5 | earth-side resistor nodes |
| I2C SDA/SCL (PN532, optional MPU-6050) | D20, D21 | |
| Bus to Nano ESP32 (extensions, §8a): TX2, RX2 | D16, D17 | TX via 1 kΩ/2 kΩ divider; RX direct |
| Bus to round dash (extensions, §8a): TX3, RX3 | D14, D15 | TX via 1 kΩ/2 kΩ divider; RX direct |

## 8. Day plan

Every day folder has `README.md` (parts, wiring table, what you learn), `teach.sh` (a do-nothing script) and, where needed, `bench/` (a one-purpose test sketch). Each day ends by compiling and uploading the controller, a short checklist of things to try, and an optional git tag/commit step.

| Day | Topic | Teaches | Firmware adds |
|---|---|---|---|
| 01 | Setup | Homebrew `arduino-cli`, AVR core, board detect, Blink upload, serial monitor; check the kit against the parts list; repo + GitHub (a step the owner runs) | — |
| 02 | Bench, power and earth | MB102 power module, terminal breakout, "battery" and "earth" rails, why loads go to earth, the USB current limit | bench: button-reads-LED |
| 03 | Controller skeleton, ignition lock, relays | relay board (opto, JD-VCC, active LOW, boot-safe), key switch on LOCK with pull-down, the state machine | `loom` sketch, console (`help/status/version`), IGN relay |
| 04 | Handlebar controls | `INPUT_PULLUP`, debouncing, short/long/double press | input module; `press/release` |
| 05 | Indicators and hazards | flasher timing (non-blocking), tell-tale, auto-cancel, lane change, hazards | indicator module, `set cancel` |
| 06 | Lights | low/high/flash logic, rear light, AHO rule, tell-tale | lights module |
| 07 | Brake and horn | parallel switches, buzzer, UK steady vs demo flash modes | brake + horn modules, `set brake_mode` |
| 08 | Starter, stand and kill | interlocks, simulated engine, load shedding, motor + flyback diode | starter module |
| 09 | LCD dashboard | LCD1602 4-bit wiring, contrast, status layout | display module |
| 10 | Fuses and lamp-out detection | earth-side sense resistors, analog reads, calibration, simulated shorts | fault module, `fault`, `calibrate` |
| 11 | Fault-finding practice | a method: symptom → circuit → check; drills where teach.sh injects a hidden fault or asks a helper to pull a wire, and the owner finds it | `fault random` (hidden until `faults reveal`) |
| 12 | RFID key | PN532 over I2C, reading tag UIDs, enrolling keys in EEPROM, the key switch replaced by an "RFID lock" driving the LOCK logic | rfid module, `key enrol/list/forget` |
| 13 *(optional)* | Alarm | MPU-6050 tilt, arm 30 s after ignition off, pre-alarm, transport mode | alarm module |
| 14 *(optional)* | Horn-button setup menu | mo.unit-style menu/option navigation on LCD + horn button | setup module |

The order can change on the day. The days that depend on each other are 03 → 04 → (05, 06, 07, 08 in any order) → 09 → 10 → 11.

## 8a. Extensions (optional, after Day 14)

Two ESP32 boards join the model as extra *modules* on the bike, alongside the Mega (the mo.unit). They are optional and come after the core days. **The core days don't change** and don't depend on any extension.

### Rules for the extensions
- **Loosely coupled and swappable.** This is a learning project, so features may be swapped in and out to try things. Each extension is one module on the Mega side (`bus`, `tipover`, `proxkey`) that can be compiled out, plus its own sketch for the ESP32 board. If an extension's board is missing or unplugged, the Mega behaves exactly as it did after Day 14.
- **The Mega stays in charge.** The ESP32 boards report events and display state. Only the Mega switches relays, and it decides what to do with a report (for example, a "tipped" message is a request that the ignition logic acts on).
- **No wired 5V signal ever reaches an ESP32 pin.** Both boards use 3.3V logic and are not 5V tolerant (see "Level shifting" below).
- **Separate toolchains.** The Nano ESP32 uses the `arduino:esp32` core and the Waveshare board uses the `esp32:esp32` core. Ext A's setup step adds them to `arduino-cli`. ESP32 sketches live in `ext/<name>/` and don't share the Mega's `firmware/` build.

### Level shifting
- No level shifter is in the kit or the parts list. Links between boards are **UART only**, so a resistor divider is enough:
  - **Mega TX → ESP32 RX:** a divider of 1 kΩ (top) and 2 kΩ (bottom) from the kit takes 5V down to about 3.3V.
  - **ESP32 TX → Mega RX:** wired directly. The Mega reads anything above 0.6 × VCC = 3.0V as HIGH, so 3.3V works but with a small margin. That margin is a teaching point.
  - The grounds are joined.
- **Optional purchase:** a pack of 4-channel BSS138 bidirectional level shifters. It's needed only for I2C or other two-way lines between boards, which the extensions avoid.
- **Waveshare connector:** its spare GPIOs (15, 16, 17, 18, 21, 33) are only on a 6-pin **SH1.0 (1.0 mm JST-SH)** connector, so a pigtail cable is needed. Check that the CNC case leaves it reachable. Any two of those GPIOs can be the UART.

### The bus
- The Mega sends a text frame on a spare hardware serial port (Serial2 for the Nano, Serial3 for the dash) about 10 times a second. Each frame is one line holding the state (ignition, engine, lights, indicators, neutral, simulated revs, faults), a sequence number and a checksum, for example `S,seq=42,ign=1,eng=1,turn=L,hi=0,n=1,rpm=1200,flt=0*5C`.
- Nodes send event lines back, for example `E,tip=1*..` or `E,key=near*..`.
- A node that hears nothing valid for about 1 s treats the link as lost (the dash shows "NO DATA"). The Mega does the same for each node's heartbeat. This is how real CAN dashes and modules behave.
- The exact frame format is fixed in Ext A's plan. The rule is that it stays plain text, so it can be read on a serial monitor.

### Extensions

| Ext | Topic | Board | Teaches | Needs |
|---|---|---|---|---|
| A | Talking between modules | Nano ESP32 | 5V vs 3.3V logic, divider maths, UART, the bus frame, checksum, heartbeat and link loss; adding the ESP32 cores | Day 03 console, Day 10 faults |
| B | Round TFT dash | Waveshare | a second "gauge cluster" that listens to the bus: tell-tales, neutral, simulated revs, fault codes; touch to change page or acknowledge a fault; "NO DATA" on link loss | Ext A, Day 09 |
| C | Tip-over sensor | Waveshare (QMI8658 IMU) | reading an IMU, angle from acceleration, a threshold with hysteresis; past about 60° the Mega cuts engine and starter until the ignition is cycled, like a bank-angle sensor | Ext B, Day 08 |
| D | Phone proximity key | Nano ESP32 (Bluetooth LE) | a phone as a key: its signal strength becomes another *lock source* behind Day 12's lock logic; why relay attacks work on keyless systems | Day 12, Ext A |
| E *(stretch)* | Wireless dash | Nano ESP32 + Waveshare | the Nano forwards the bus to the dash over ESP-NOW, so the dash needs no wire | Ext A, Ext B |

The order can change. Each extension gets its own plan (`docs/superpowers/plans/`) and task issues when it's reached, as the days do.

## 8b. Virtual benches (added 2026-12-30)

Each day has a virtual version of its bench that opens in [Velxio](https://velxio.dev). Days 1 to 5 were made together. **From Day 6 on, a day's virtual bench is made with the rest of that day's material, not ahead of it.** The same goes for the extensions.

### What each new day adds
- The day's last wiring step in `WIRED`, and its sketches in `SKETCHES`, in `tools/sim.py`. The circuit comes from `tools/breadboard.py`, so new wiring is only written once.
- A stand-in for any part Velxio hasn't got, and a line in the README saying so.
- Tests in `test/py/test_sim.py`: the lamps that should light, and each fault in the day's "Breaking it on purpose" table.
- A "Try it without the bench" section in the day's README.
- A run through in Velxio before the day is finished, with the faults first.

### Rules
- **Batteries, not Velxio's power supply.** Velxio joins any part's `GND` or `VSS` pin to earth without a wire, which hides an earth fault. The supply does it, and so do the LCD and the potentiometer.
- Velxio's code is AGPL-3.0 and this repo is public domain. Our own circuit files are fine here. Its code and artwork are not.

### What's coming

| Day or extension | What to plan for |
|---|---|
| 6, 7 | Relays 3, 4, 7 and 8 on the made-up relay board. The buzzer's there |
| 8 | No DC motor in Velxio, so an LED plays the starter |
| 9 | The LCD and its potentiometer both earth themselves, so keep them out of any earth-fault exercise |
| 10, 11 | Lamp sensing needs real voltages at A0 to A5, on 4.5V batteries. The drills can be deleted wires |
| 12 | No PN532. A custom chip, or keep the key |
| 13 | The MPU6050's there. Check its `GND` pin against the rule above |
| 14 | Nothing new |
| Ext A, D, E | Two boards in one circuit. The `.zip` import only brings in the first, so the second is added by hand and the project saved in Velxio's own format. Bluetooth and ESP-NOW need checking first |
| Ext B, C | Check whether Velxio has the round Waveshare board and its motion sensor before planning a bench |

## 9. Repo layout

```
README.md                  what it is, teaching-model disclaimer, day table, how to run teach.sh
LICENSE                    Unlicense (as pihut-advent)
.gitignore
lib/do-nothing.sh          copied from do-nothing-scripting-template (which grew out of pihut-advent)
lib/loom.sh                shared helpers for teach scripts (port detection, compile/upload, send console command)
firmware/loom/loom.ino     setup()/loop() only: wires the modules together
firmware/loom/src/         one .h/.cpp per module (pins, inputs, ignition, indicators, lights, brake, horn,
                           starter, display, faults, console, settings, rfid, alarm)
test/                      host-side unit tests of the pure logic (make test, clang++)
dayNN/README.md, dayNN/teach.sh, dayNN/bench/<sketch>/
dayNN/sim/diagram.json      the day's virtual bench, made by `make sim` (§8b)
ext/<name>/                ESP32 sketches and lessons for the optional extensions (§8a)
docs/wiring/               per-day wiring tables + ASCII diagrams; full pin map
docs/superpowers/specs/    this document
blog/                      draft posts, one per day, in the owner's voice
```

### Code structure
- **Logic is kept apart from hardware.** Each module's decisions (flasher timing, press classification, starter interlocks) are plain C++ that takes inputs and the time in ms and returns output states. It's tested on the Mac with `make test`. A thin Arduino layer reads the pins and writes the relays. This lets most behaviour be test-driven without the board, and keeps each module small and readable.
- **No `delay()` in the controller.** Everything is timer-driven from `millis()`.
- The libraries used, installed with `arduino-cli lib install` in a teach step, are `LiquidCrystal` and an Adafruit PN532 (or equivalent) library. The builder chooses the exact library and pins the version in `lib/loom.sh`.

### Shared timings (defaults, in `config.h`)
- Debounce: 30 ms.
- tap < 250 ms; long press ≥ 1000 ms; light-off hold ≥ 2000 ms; double-click gap ≤ 400 ms.
- Crank-to-run: 1500 ms. Hazard hold: 2000 ms. Flasher: 1.5 Hz, 50% duty (3 Hz on lamp failure).

### Lamp sense with parallel lamps
- Each indicator side has two LEDs (front and rear) in parallel, sharing one earth-side sense resistor.
- One LED pulled → roughly half the normal reading → **one bulb failed**. That side flashes at double rate, as the rules require.
- Both pulled → ~0 → the circuit is open.

### Talking to the console from teach scripts
- The Mega **resets when a serial port is opened** (DTR). A one-shot "send `status`" step would therefore reset the controller and lose its state.
- So teach scripts either tell the owner to keep `arduino-cli monitor` open in a second terminal (a `manual` step), or use a small helper that opens the port without asserting DTR. The builder chooses which. **Whatever is chosen must not reset the board mid-exercise.**

## 9a. GitHub
- Public repo `abuxton/mc-loom-sim`, Unlicense.
- It's created by a Day 01 `cmd` step that the owner chooses to run (`gh repo create … --public`). Nothing is pushed without the owner choosing it.

## 10. Left to the builder

- The exact library choices and versions, the module boundaries inside `src/`, and the host test framework (a single-header framework or plain asserts).
- Resistor values for the LEDs and sense nodes, picked from what's in the kit. Target about 10–15 mA per LED and a sense reading that clearly separates on, off and open.
- The wording of each teach step, in the same tone as pihut-advent: one idea per `explain`, physical actions as `manual`, everything runnable as `cmd`.
- Whether Day 09 (the LCD) moves earlier, if status on a screen helps debug Days 04–08.
- The ASCII wiring diagram style.
