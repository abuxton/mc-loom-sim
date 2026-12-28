#!/usr/bin/env bash
# Checks on the Day 4 lesson: shape, dry run, where you can stop, and that pins and timings agree everywhere.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

L="day04/teach.sh"

list="$(/bin/bash "$L" --list 2>&1)"
assert_eq "$(printf '%s\n' "$list" | tail -n +2 | wc -l | tr -d ' ')" "33" "Day 4 has 33 steps"

dry="$(/bin/bash "$L" --dry-run 2>&1)"; rc=$?
assert_eq "$rc" "0" "--dry-run exits 0"
flat="$(printf '%s\n' "$dry" | tr '\n' ' ' | tr -s ' ')"
readme="$(cat day04/README.md)"

step_n() { printf '%s\n' "$list" | sed -n "s/^ *\([0-9]*\)\. .*$1.*/\1/p"; }

# The step numbers the text quotes are the right ones.
stop="$(step_n "Stop here")"
help="$(/bin/bash "$L" --help 2>&1 | tr '\n' ' ' | tr -s ' ')"
assert_contains "$help" "Steps 1 to $stop need nothing new" "description says where the no-buttons half ends"
assert_contains "$readme" "Steps 1 to $stop only need" "README says the same"
assert_contains "$flat" "./day04/teach.sh --from $((stop + 1))" "lesson says how to carry on"
assert_contains "$readme" "./day04/teach.sh --from $((stop + 1))" "README says how to carry on"
assert_eq "$(step_n "Get the handlebar parts")" "$((stop + 1))" "and that's where the handlebars start"
assert_contains "$flat" "open tools/monitor.command" "monitor step opens the monitor"
assert_not_contains "$flat" "loom_monitor_cmd" "and doesn't just print a command"
assert_eq "$([ -x tools/monitor.command ] && echo yes)" "yes" "the monitor can be run"
upload_n="$(step_n "Upload the controller")"
assert_contains "$flat" "The key comes back at step $upload_n," "bounce step says when the key's back"
assert_contains "$readme" "the controller goes on at step $upload_n" "README says the same"
assert_contains "$flat" "The worst bounce from step $(step_n "Catch it bouncing")" "bounce step number"
assert_eq "$(( $(step_n "Unplug everything") < $(step_n "Earth the handlebars") ))" "1" "unplugged before any wiring"

assert_eq "$(( $(step_n "Prove nothing") == $(step_n "Fit the breakout") + 1 ))" "1" "Day 3 is checked straight after the breakout goes on"
assert_contains "$(cat docs/wiring/day04-step06.svg)" "handlebars at step $(step_n "Wire the five signals")." "breakout picture's step number"

# The lesson, the README, the firmware and the pin map agree.
pins="$(cat firmware/loom/src/pins.h)"
map="$(cat docs/wiring/pin-map.md)"
assert_contains "$pins" "{ Left, Right, Light, Start, Horn, Aux2 }" "firmware's button order"
assert_contains "$pins" "{23, 24, 25, 26, 27, 32}" "firmware's button pins"
assert_contains "$map" "| TURN_L, TURN_R | D23, D24 |" "pin map: indicators"
for pair in "LIGHT:25" "START:26" "HORN:27"; do
  assert_contains "$map" "| ${pair%:*} | D${pair#*:} |" "pin map: ${pair%:*}"
done
while read -r pin hole name; do
  assert_contains "$flat" "Mega $pin to $hole, $name" "lesson wires $name"
  assert_contains "$readme" "| Mega $pin | $hole | $name |" "README wires $name"
done <<EOF
D23 a29 LEFT
D24 a23 RIGHT
D25 a17 LIGHT
D26 a11 START
D27 a5 HORN
EOF
assert_contains "$(cat day04/bench/bounce/bounce.ino)" "AUX2_BUTTON = 32" "bounce sketch watches AUX2"

config="$(cat firmware/loom/src/config.h)"
assert_contains "$config" 'LOOM_VERSION "day 4"' "firmware says day 4"
assert_contains "$config" "TAP_MS = 250;" "tap time matches the design"
assert_contains "$config" "HOLD_MS = 1000;" "hold time matches the design"
assert_contains "$config" "DOUBLE_MS = 400;" "double time matches the design"

# Each picture exists, and belongs to the step that shows it.
pics="$(printf '%s\n' "$dry" | awk '/━━ Step /{n=$3; sub(":","",n)} /Picture: open /{print n, $NF}')"
assert_eq "$(printf '%s\n' "$pics" | wc -l | tr -d ' ')" "7" "seven steps have a picture"
while read -r n pic; do
  assert_eq "$pic" "docs/wiring/day04-step$(printf %02d "$n").svg" "step $n shows its own picture"
  assert_file_present "$pic" "picture for step $n"
done <<EOF
$pics
EOF

push="$(printf '%s\n' "$dry" | grep -A8 'Push and tag Day 4')"
assert_contains "$push" 'git branch --show-current' "push step checks the branch first"
assert_contains "$push" 'git push -f origin day-04' "push step can re-publish a moved tag"

t_summary
