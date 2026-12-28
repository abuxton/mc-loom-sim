#!/usr/bin/env bash
# Every lesson opens the monitor the same way, status always works in it, and every
# upload says what it stops.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

for lesson in day*/teach.sh; do
  day="${lesson%/teach.sh}"
  dry="$(/bin/bash "$lesson" --dry-run 2>&1)"
  step="$(printf '%s\n' "$dry" | awk '/━━ Step /{ if (s ~ /\$ open tools\/monitor.command/) printf "%s", s; s="" } { s = s $0 " " }' | tr -s ' ')"
  assert_contains "$step" "open tools/monitor.command" "$day: a step opens the monitor"
  assert_contains "$step" "ype status and press Enter" "$day: and asks for status"
  bad="$(printf '%s\n' "$dry" | awk '
    /━━ Step /{ title=$0; works=stops=0 } /- (Works|Back): /{ works=1 } /- Stops: /{ stops=1 }
    /\$ .*loom_upload/{ seen=1; if (!works || !stops) print title } END{ if (!seen) print "no uploads found" }')"
  assert_eq "$bad" "" "$day: every upload says what works and what stops"
  assert_not_contains "$dry" "loom_monitor_cmd" "$day: nothing only prints the command"
done

for sketch in $(grep -l 'Serial.begin' day*/bench/*/*.ino) firmware/loom/src/console.cpp; do
  assert_contains "$(cat "$sketch")" '"status") == 0' "$sketch answers status"
done

t_summary
