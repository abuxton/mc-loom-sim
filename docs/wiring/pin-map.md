# Pin map

Every wire on the Mega, in one place. Each day's README links here, and the firmware's `pins.h` (from Day 3) must match it. Source: [design §7](../superpowers/specs/2026-12-08-mc-loom-sim-design.md). For how it's actually wired on a given day, see that day's diagram, `dayNN.svg` in this folder, drawn from `dayNN.yaml` by `make wiring`.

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
| Bus to Nano ESP32 (extensions, design §8a): TX2, RX2 | D16, D17 | TX via 1 kΩ/2 kΩ divider; RX direct |
| Bus to round dash (extensions, design §8a): TX3, RX3 | D14, D15 | TX via 1 kΩ/2 kΩ divider; RX direct |

