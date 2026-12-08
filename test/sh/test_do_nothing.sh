#!/usr/bin/env bash
# Tests for lib/do-nothing.sh, driven through a three-step fixture lesson.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

FIX="test/sh/fixture_teach.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
n=0
fresh() { n=$((n + 1)); export FIXTURE_OUT="$TMP/out.$n"; }

fresh
out="$(/bin/bash "$FIX" --list)"
assert_contains "$out" "  1. [explain]  One" "--list shows step 1 as explain"
assert_contains "$out" "  2. [manual]   Two" "--list shows step 2 as manual"
assert_contains "$out" "  3. [command]  Three" "--list shows step 3 as command"

fresh
out="$(/bin/bash "$FIX" --dry-run)"
assert_contains "$out" "(dry-run: not executed)" "--dry-run marks the command as not executed"
assert_file_absent "$FIXTURE_OUT" "--dry-run does not run the command"

fresh
out="$(printf '\n\nr\n' | /bin/bash "$FIX")"
assert_file_present "$FIXTURE_OUT" "[r] runs the command"
assert_contains "$out" "✔ done" "[r] reports done"
assert_contains "$out" "All steps finished" "stepped mode reaches the end"

fresh
out="$(printf '\n\ns\n' | /bin/bash "$FIX")"
assert_file_absent "$FIXTURE_OUT" "[s] does not run the command"
assert_contains "$out" "skipped" "[s] reports skipped"

fresh
out="$(/bin/bash "$FIX" --from 3 --dry-run)"
assert_not_contains "$out" "Step 1:" "--from 3 hides step 1"
assert_contains "$out" "Step 3: Three" "--from 3 shows step 3"

fresh
err="$(/bin/bash "$FIX" --from 9 2>&1 >/dev/null)"; rc=$?
assert_eq "$rc" "2" "--from out of range exits 2"
assert_contains "$err" "--from must be between 1 and 3" "--from out of range explains the range"

fresh
/bin/bash "$FIX" --bogus >/dev/null 2>&1; rc=$?
assert_eq "$rc" "2" "an unknown option exits 2"

t_summary
