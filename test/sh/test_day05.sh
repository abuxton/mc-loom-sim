#!/usr/bin/env bash
# Checks on the Day 5 lesson: shape, dry run, where you can stop, and that pins and timings agree everywhere.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

L="day05/teach.sh"

list="$(/bin/bash "$L" --list 2>&1)"
assert_eq "$(printf '%s\n' "$list" | tail -n +2 | wc -l | tr -d ' ')" "34" "Day 5 has 34 steps"

dry="$(/bin/bash "$L" --dry-run 2>&1)"; rc=$?
assert_eq "$rc" "0" "--dry-run exits 0"
flat="$(printf '%s\n' "$dry" | tr '\n' ' ' | tr -s ' ')"
readme="$(cat day05/README.md)"

step_n() { printf '%s\n' "$list" | sed -n "s/^ *\([0-9]*\)\. .*$1.*/\1/p"; }

# The step numbers the text quotes are the right ones.
stop="$(step_n "Indicate with one lamp")"
help="$(/bin/bash "$L" --help 2>&1 | tr '\n' ' ' | tr -s ' ')"
assert_contains "$help" "Steps 1 to $stop need one LED" "description says where the first half ends"
assert_contains "$readme" "Steps 1 to $stop only need one LED" "README says the same"
assert_contains "$flat" "./day05/teach.sh --from $((stop + 1))" "lesson says how to carry on"
assert_contains "$readme" "./day05/teach.sh --from $((stop + 1))" "README says how to carry on"
assert_eq "$(step_n "Unplug it all again")" "$((stop + 1))" "and that's where the lamps start"
upload_n="$(step_n "Upload the controller")"
assert_contains "$flat" "They come back at step $upload_n," "flasher step says when the key's back"
assert_contains "$readme" "the controller goes on at step $upload_n" "README says the same"
assert_contains "$flat" "The two numbers from step $(step_n "Miss some taps")" "taps step number"
assert_eq "$(( $(step_n "Unplug everything") < $(step_n "Wire the tell-tale") ))" "1" "unplugged before the tell-tale"
assert_eq "$(( $(step_n "Unplug it all again") < $(step_n "Wire relays 5 and 6") ))" "1" "unplugged before the relays"
assert_eq "$(( $(step_n "Feed the lamps") < $(step_n "power up again") ))" "1" "checked before the power goes on"

# The lesson, the README, the firmware and the pin map agree.
pins="$(cat firmware/loom/src/pins.h)"
map="$(cat docs/wiring/pin-map.md)"
assert_contains "$pins" "PIN_TELL_TURN = 7;" "firmware's tell-tale pin"
assert_contains "$pins" "{40, 41, 42, 43, 44, 45, 46, 47}" "firmware's relay pins"
assert_contains "$pins" "{ Ign, Starter, Low, High, TurnL, TurnR, Brake, Horn }" "firmware's relay order"
assert_contains "$map" "IGN, STARTER, LOW, HIGH, TURN_L, TURN_R, BRAKE, HORN" "pin map's relay order"
assert_contains "$map" "| Tell-tales: indicator (green)" "pin map: the tell-tale"
while IFS='|' read -r from to; do
  assert_contains "${flat//NO, to/NO to}" "${from} to $to" "lesson wires $from"
  assert_contains "$readme" "| $from | $to |" "README wires $from"
done <<EOT
Mega D7|a48
Mega D44|IN5
Mega D45|IN6
K5's right-hand screw, NO|a29
K6's right-hand screw, NO|a11
b29|f29
b11|f11
EOT
while IFS='|' read -r lamp long short res; do
  assert_contains "$flat" "$lamp: long leg $long, short leg $short. Resistor $res" "lesson fits $lamp"
  assert_contains "$readme" "| $lamp | $long | $short | $res" "README fits $lamp"
done <<EOT
FRONT LEFT|e29|e27|a27
FRONT RIGHT|e11|e9|a9
REAR LEFT|h29|h27|j27
REAR RIGHT|h11|h9|j9
EOT
sketch="$(cat day05/bench/flasher/flasher.ino)"
assert_contains "$sketch" "TELL_TALE = 7;" "flasher sketch uses the tell-tale"
assert_contains "$sketch" "LEFT_BUTTON = 23;" "flasher sketch watches LEFT"
assert_contains "$sketch" "HALF_FLASH_MS = 333;" "flasher sketch flashes at the controller's rate"

config="$(cat firmware/loom/src/config.h)"
assert_contains "$config" 'LOOM_VERSION "day 5"' "firmware says day 5"
assert_contains "$config" "FLASH_ON_MS = 333;" "on for a third of a second"
assert_contains "$config" "FLASH_MS = 666;" "90 a minute matches the design"
assert_contains "$config" "LANE_CHANGE_FLASHES = 3;" "lane change matches the design"
assert_contains "$config" "HAZARD_MS = 2000;" "hazard time matches the design"
assert_contains "$config" "CANCEL_DEFAULT_S = 20;" "auto-cancel default matches the design"

# Each picture exists, and belongs to the step that shows it.
pics="$(printf '%s\n' "$dry" | awk '/━━ Step /{n=$3; sub(":","",n)} /Picture: open /{print n, $NF}')"
assert_eq "$(printf '%s\n' "$pics" | wc -l | tr -d ' ')" "9" "nine steps have a picture"
while read -r n pic; do
  assert_eq "$pic" "docs/wiring/day05-step$(printf %02d "$n").svg" "step $n shows its own picture"
  assert_file_present "$pic" "picture for step $n"
  assert_contains "$readme" "../$pic" "README shows it too"
done <<EOT
$pics
EOT

push="$(printf '%s\n' "$dry" | grep -A8 'Push and tag Day 5')"
assert_contains "$push" 'git branch --show-current' "push step checks the branch first"
assert_contains "$push" 'git push -f origin day-05' "push step can re-publish a moved tag"

t_summary
