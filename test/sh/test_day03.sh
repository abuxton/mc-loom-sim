#!/usr/bin/env bash
# Checks on the Day 3 lesson: shape, dry run, the power warnings, and that the pins agree everywhere.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

L="day03/teach.sh"

list="$(/bin/bash "$L" --list 2>&1)"
assert_eq "$(printf '%s\n' "$list" | tail -n +2 | wc -l | tr -d ' ')" "34" "Day 3 has 34 steps"

dry="$(/bin/bash "$L" --dry-run 2>&1)"; rc=$?
assert_eq "$rc" "0" "--dry-run exits 0"
flat="$(printf '%s\n' "$dry" | tr '\n' ' ' | tr -s ' ')"

step_n() { printf '%s\n' "$list" | sed -n "s/^ *\([0-9]*\)\. .*$1.*/\1/p"; }

# Power: the jumper would join the two 5V supplies.
assert_contains "$flat" "joins the Mega's 5V to the battery's 5V" "says why the jumper comes off"
assert_eq "$(( $(step_n "jumper off") < $(step_n "Wire the coil side") ))" "1" "jumper comes off before any wiring"
assert_eq "$(( $(step_n "Unplug everything") < $(step_n "jumper off") ))" "1" "unplugged before anything is touched"
assert_contains "$flat" "not to the BATT rail" "keeps the key off the BATT rail"
for title in "Wire the ignition feed" "Wire the key"; do
  assert_contains "$(printf '%s\n' "$dry" | grep -A3 "Step .*: $title")" "unplug everything first" "$title: unplugged first"
done

# The lesson, the firmware and the pin map agree.
pins="$(cat firmware/loom/src/pins.h)"
map="$(cat docs/wiring/pin-map.md)"
assert_contains "$pins" "PIN_LOCK = 22" "firmware has LOCK on D22"
assert_contains "$map" "| LOCK (key / RFID) | D22 |" "pin map has LOCK on D22"
assert_contains "$flat" "Mega D22 to a61" "lesson wires LOCK to D22"
assert_contains "$pins" "{40, 41, 42, 43, 44, 45, 46, 47}" "firmware has the relays on D40 to D47"
assert_contains "$map" "| D40–D47 | IGN, STARTER, LOW, HIGH, TURN_L, TURN_R, BRAKE, HORN; active LOW |" "pin map has the same relays"
assert_contains "$pins" "{ Ign, Starter, Low, High, TurnL, TurnR, Brake, Horn }" "firmware has them in the same order"
assert_contains "$(cat day03/bench/relay_click/relay_click.ino)" "IGN_RELAY = 40" "test sketch clicks relay 1"
assert_contains "$flat" "Mega D40 to IN1" "lesson wires relay 1 to D40"

# Off before output, or every relay clicks at power-up.
for f in firmware/loom/src/relays.cpp day03/bench/relay_click/relay_click.ino; do
  first="$(grep -oE '^ *(digitalWrite\(.*HIGH\)|pinMode\(.*OUTPUT\))' "$f" | head -1)"
  assert_contains "$first" "HIGH" "$f sets HIGH before OUTPUT"
done
assert_eq "$(sed -n '/void setup/,/}/p' firmware/loom/loom.ino | sed -n 2p | grep -c relaysBegin)" "1" "relays go off first in setup()"

# Each picture exists, and belongs to the step that shows it.
pics="$(printf '%s\n' "$dry" | awk '/━━ Step /{n=$3; sub(":","",n)} /Picture: open /{print n, $NF}')"
assert_eq "$(printf '%s\n' "$pics" | wc -l | tr -d ' ')" "6" "six steps have a picture"
while read -r n pic; do
  assert_eq "$pic" "docs/wiring/day03-step$n.svg" "step $n shows its own picture"
  assert_file_present "$pic" "picture for step $n"
done <<EOF
$pics
EOF

push="$(printf '%s\n' "$dry" | grep -A8 'Push and tag Day 3')"
assert_contains "$push" 'git branch --show-current' "push step checks the branch first"
assert_contains "$push" 'git push -f origin day-03' "push step can re-publish a moved tag"

t_summary
