#!/usr/bin/env bash
# Checks on the Day 1 lesson: shape, dry run, and the steps that must not surprise anyone.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

L="day01/teach.sh"

list="$(/bin/bash "$L" --list 2>&1)"
assert_eq "$(printf '%s\n' "$list" | tail -n +2 | wc -l | tr -d ' ')" "24" "Day 1 has 24 steps"

dry="$(/bin/bash "$L" --dry-run 2>&1)"; rc=$?
assert_eq "$rc" "0" "--dry-run exits 0"
assert_eq "$(printf '%s\n' "$dry" | grep -c '(dry-run: not executed)')" "14" "Day 1 has 14 command steps"
assert_contains "$(printf '%s\n' "$dry" | grep -A4 'Talk to the Mega')" "second terminal" "monitor step says use a second terminal"
assert_contains "$list" "Rosetta" "Day 1 checks for Rosetta 2 before compiling"
assert_contains "$(printf '%s\n' "$dry" | grep -A6 'Install arduino-cli')" "already installed" "arduino-cli install is safe to re-run"
assert_contains "$(printf '%s\n' "$dry" | grep -A6 'Install the AVR core')" "already installed" "AVR core install is safe to re-run"

# "Find the board" with nothing plugged in: explain, don't print an empty port.
find_cmd="$(printf '%s\n' "$dry" | grep -A8 'Find the board' | sed -n 's/^   \$ //p' | head -1)"
empty="$(mktemp -d)"
found="$(LOOM_DEV_DIR="$empty" bash -c "$find_cmd" 2>&1)"
rmdir "$empty"
assert_contains "$found" "No board found" "Find the board explains a missing board"
assert_not_contains "$found" "will use: " "Find the board doesn't show an empty port"

t_summary
