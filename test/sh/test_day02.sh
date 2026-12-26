#!/usr/bin/env bash
# Checks on the Day 2 lesson: shape, dry run, and the power warnings that must not go missing.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

L="day02/teach.sh"

list="$(/bin/bash "$L" --list 2>&1)"
assert_eq "$(printf '%s\n' "$list" | tail -n +2 | wc -l | tr -d ' ')" "27" "Day 2 has 27 steps"

dry="$(/bin/bash "$L" --dry-run 2>&1)"; rc=$?
assert_eq "$rc" "0" "--dry-run exits 0"
assert_eq "$(printf '%s\n' "$dry" | grep -c '(dry-run: not executed)')" "8" "Day 2 has 8 command steps"
flat="$(printf '%s\n' "$dry" | tr '\n' ' ' | tr -s ' ')"

# Power: the wrong socket or joined 5Vs could damage something.
assert_contains "$flat" "USB socket: this is an OUTPUT" "says the module's USB socket is an output"
assert_contains "$flat" "6.5 to 9V, centre positive" "gives the module's input voltage and polarity"
assert_contains "$flat" "never join the Mega's 5V to the BATT rail" "warns against joining the two 5V supplies"

# Everything is unplugged before any wiring starts.
unplug_n="$(printf '%s\n' "$list" | sed -n 's/^ *\([0-9]*\)\. .*Unplug everything.*/\1/p')"
fit_n="$(printf '%s\n' "$list" | sed -n 's/^ *\([0-9]*\)\. .*Fit the breakout.*/\1/p')"
assert_eq "$((unplug_n < fit_n))" "1" "unplug comes before fitting the breakout"

# The sketch and the lesson agree with the pin map.
sketch="$(cat day02/bench/button_led/button_led.ino)"
assert_contains "$sketch" "AUX2_BUTTON = 32" "button is on D32"
assert_contains "$sketch" "AUX2_LAMP = 6" "lamp is on D6"
assert_contains "$flat" "D32 to a52, one leg of the button" "lesson wires the button to D32"
assert_contains "$flat" "D6 to a42" "lesson wires the lamp to D6"
assert_contains "$(cat docs/wiring/pin-map.md)" "| AUX1_IN, AUX2_IN | D31, D32 |" "pin map has AUX2_IN on D32"
assert_contains "$(cat docs/wiring/pin-map.md)" "| AUX2 out | D6 |" "pin map has AUX2 out on D6"

# Every picture a step points at exists.
for pic in $(printf '%s\n' "$dry" | sed -n 's/.*Picture: open //p'); do
  assert_file_present "$pic" "picture for the lesson: $pic"
done
assert_eq "$(printf '%s\n' "$dry" | grep -c 'Picture: open ')" "6" "six steps have a picture"

push="$(printf '%s\n' "$dry" | grep -A8 'Push and tag Day 2')"
assert_contains "$push" 'git branch --show-current' "push step checks the branch first"
assert_contains "$push" 'git push -f origin day-02' "push step can re-publish a moved tag"

t_summary
