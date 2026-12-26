#!/usr/bin/env bash
# Checks on the Day 1 lesson: shape, dry run, and the steps that must not surprise anyone.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

L="day01/teach.sh"

list="$(/bin/bash "$L" --list 2>&1)"
assert_eq "$(printf '%s\n' "$list" | tail -n +2 | wc -l | tr -d ' ')" "29" "Day 1 has 29 steps"

dry="$(/bin/bash "$L" --dry-run 2>&1)"; rc=$?
assert_eq "$rc" "0" "--dry-run exits 0"
assert_eq "$(printf '%s\n' "$dry" | grep -c '(dry-run: not executed)')" "17" "Day 1 has 17 command steps"
talk="$(printf '%s\n' "$dry" | grep -A10 'Talk to the Mega' | tr '\n' ' ' | tr -s ' ')"
assert_contains "$talk" "second terminal" "monitor step says use a second terminal"
assert_contains "$talk" "Press [r]" "monitor step: [r] only prints the command, so it's the safe key"
assert_not_contains "$talk" "Use [m]" "monitor step doesn't send the owner to [m]"
assert_contains "$list" "Rosetta" "Day 1 checks for Rosetta 2 before compiling"
assert_contains "$(printf '%s\n' "$dry" | grep -A6 'Install arduino-cli')" "already installed" "arduino-cli install is safe to re-run"
assert_contains "$(printf '%s\n' "$dry" | grep -A6 'Install the AVR core')" "already installed" "AVR core install is safe to re-run"

# "Find the board" with nothing plugged in: explain, don't print an empty port.
find_cmd="$(printf '%s\n' "$dry" | grep -A14 'Find the board' | sed -n 's/^   \$ //p' | head -1)"
empty="$(mktemp -d)"
found="$(LOOM_DEV_DIR="$empty" bash -c "$find_cmd" 2>&1)"
rmdir "$empty"
assert_contains "$found" "No board found" "Find the board explains a missing board"
assert_not_contains "$found" "will use: " "Find the board doesn't show an empty port"

# The Homebrew step tells you which step to come back to: itself.
brew_n="$(printf '%s\n' "$list" | sed -n 's/^ *\([0-9]*\)\. .*Is Homebrew there.*/\1/p')"
assert_contains "$(printf '%s\n' "$dry" | tr '\n' ' ' | tr -s ' ')" "come back with --from $brew_n." "Homebrew step points back at itself"

# Reading it on an iPad, and off a Mac generally.
assert_contains "$list" "On an iPad?" "Day 1 says what works on an iPad"
rosetta_cmd="$(printf '%s\n' "$dry" | grep -A12 'Rosetta 2 (' | sed -n 's/^   \$ //p' | head -1)"
if [ "$(uname -s)" != Darwin ]; then
  assert_contains "$(bash -c "$rosetta_cmd" 2>&1)" "Not an Apple Silicon Mac" "Rosetta step does nothing off a Mac"
fi
assert_contains "$(/bin/bash "$L" --help)" "./day01/teach.sh" "--help shows the path to type"

# Push/tag: only from main, and a re-run can move a tag that's already published.
push="$(printf '%s\n' "$dry" | grep -A8 'Push and tag Day 1')"
assert_contains "$push" 'git branch --show-current' "push step checks the branch first"
assert_contains "$push" 'git push -f origin day-01' "push step can re-publish a moved tag"

# Rosetta may want an admin password.
assert_contains "$(printf '%s\n' "$dry" | grep -A8 'Rosetta 2' | tr '\n' ' ')" "sudo" "Rosetta step mentions sudo/admin"

# WireViz: today's diagram is drawn, and the installs are safe to re-run.
assert_contains "$(printf '%s\n' "$dry" | grep -A12 "Draw today's loom")" "make wiring" "Day 1 draws its wiring diagram"
assert_contains "$(printf '%s\n' "$dry" | grep -A6 'Graphviz')" "already installed" "Graphviz install is safe to re-run"
assert_contains "$(printf '%s\n' "$dry" | grep -A6 'Install WireViz')" "already installed" "WireViz install is safe to re-run"

t_summary
