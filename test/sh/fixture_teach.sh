#!/usr/bin/env bash
# A three-step lesson used by test_do_nothing.sh. Writes to $FIXTURE_OUT when step 3 runs.
cd "$(dirname "$0")/../.." || exit 1
# shellcheck source=lib/do-nothing.sh
. lib/do-nothing.sh

DN_TITLE="Fixture"

dn_steps() {
  explain "One" "Read me."
  manual "Two" "Do me."
  cmd "Three" "Touch a file." "touch \"$FIXTURE_OUT\""
}

dn_main "$@"
