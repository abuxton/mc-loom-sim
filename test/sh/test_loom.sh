#!/usr/bin/env bash
# Tests for lib/loom.sh. Fake /dev in a temp dir, and a stub arduino-cli that logs its arguments.
cd "$(dirname "$0")/../.." || exit 1
. test/sh/assert.sh

ROOT="$(mktemp -d)"
trap 'rm -rf "$ROOT"' EXIT
mkdir -p "$ROOT/bin"
cat > "$ROOT/bin/arduino-cli" <<'STUB'
#!/usr/bin/env bash
echo "$*" >> "$STUB_LOG"
STUB
chmod +x "$ROOT/bin/arduino-cli"

c=0
# Each case: a fresh fake /dev, a fresh log, and no LOOM_PORT.
setup() { # device names...
  c=$((c + 1))
  DEV="$ROOT/dev$c"; mkdir -p "$DEV"
  for d in "$@"; do touch "$DEV/$d"; done
  export LOOM_DEV_DIR="$DEV" STUB_LOG="$ROOT/log$c" PATH="$ROOT/bin:$PATH"
  unset LOOM_PORT
}
run() { # command... → sets out, err, rc
  out="$( { bash -c ". lib/loom.sh && $*" 2>"$ROOT/err"; } )"; rc=$?
  err="$(cat "$ROOT/err")"
}

setup
run loom_port
assert_eq "$rc" "1" "no board: loom_port fails"
assert_contains "$err" "No board found" "no board: says so"

setup cu.usbmodem1101
run loom_port
assert_eq "$out" "$DEV/cu.usbmodem1101" "one usbmodem: found"

setup cu.wchusbserial1420
run loom_port
assert_eq "$out" "$DEV/cu.wchusbserial1420" "CH340 clone (wchusbserial): found"

setup ttyACM0
run loom_port
assert_eq "$out" "$DEV/ttyACM0" "Linux, genuine Mega (ttyACM): found"

setup ttyUSB0
run loom_port
assert_eq "$out" "$DEV/ttyUSB0" "Linux, CH340 clone (ttyUSB): found"

setup cu.usbmodem1101 cu.usbserial-1
run loom_port
assert_eq "$rc" "1" "two boards: loom_port fails"
assert_contains "$err" "More than one board found" "two boards: says so"
assert_contains "$err" "export LOOM_PORT=" "two boards: says how to pick"

setup
LOOM_PORT=/dev/cu.x run loom_port
assert_eq "$out" "/dev/cu.x" "LOOM_PORT overrides detection"

setup cu.usbmodem1101
run loom_upload day01/bench/flasher
assert_eq "$(sed -n 1p "$STUB_LOG")" "compile --fqbn arduino:avr:mega:cpu=atmega2560 day01/bench/flasher" "upload compiles first"
assert_eq "$(sed -n 2p "$STUB_LOG")" "upload -p $DEV/cu.usbmodem1101 --fqbn arduino:avr:mega:cpu=atmega2560 day01/bench/flasher" "then uploads to the port"

setup
run loom_upload day01/bench/flasher
assert_eq "$rc" "1" "upload with no board fails"
assert_file_absent "$STUB_LOG" "upload with no board never calls arduino-cli"

setup cu.usbmodem1101
exec 9<"$DEV/cu.usbmodem1101"
run loom_upload day01/bench/flasher
exec 9<&-
assert_eq "$rc" "1" "upload stops if the monitor has the port"
assert_contains "$err" "press Ctrl-C to stop it" "and says how to free it"
assert_file_absent "$STUB_LOG" "and never calls arduino-cli"

setup cu.usbmodem1101
run loom_monitor_cmd
assert_eq "$out" "arduino-cli monitor -p $DEV/cu.usbmodem1101 --config baudrate=115200" "monitor command is shown"

setup cu.usbmodem1101
out="$(tools/monitor.command </dev/null 2>&1)"
assert_eq "$(cat "$STUB_LOG")" "monitor -p $DEV/cu.usbmodem1101 --config baudrate=115200" "monitor.command opens the monitor"
assert_contains "$out" "Ctrl-C closes it" "monitor.command says how to stop"

setup cu.usbmodem1101
exec 9<"$DEV/cu.usbmodem1101"
out="$(tools/monitor.command </dev/null 2>&1)"; rc=$?
exec 9<&-
assert_eq "$rc" "1" "monitor.command stops if the port's in use"
assert_contains "$out" "already using" "and says why"
assert_file_absent "$STUB_LOG" "and never calls arduino-cli"

setup
out="$(tools/monitor.command </dev/null 2>&1)"
assert_contains "$out" "No board found" "monitor.command with no board: says so"

setup cu.usbmodem1101
run '. lib/loom.sh && loom_port'
assert_eq "$rc" "0" "sourcing twice is safe"

# The owner's login shell is zsh, and the lessons ask them to source loom.sh there.
# zsh aborts on a glob that matches nothing unless loom_port guards against it.
if command -v zsh >/dev/null 2>&1; then
  setup cu.usbmodem1101
  out="$(zsh -c '. lib/loom.sh && loom_port' 2>&1)"
  assert_eq "$out" "$DEV/cu.usbmodem1101" "zsh: one usbmodem found (other globs empty)"
  setup
  out="$(zsh -c '. lib/loom.sh && loom_port' 2>&1)"
  assert_contains "$out" "No board found" "zsh: no board explained"
fi

t_summary
