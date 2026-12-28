#!/usr/bin/env bash
# loom.sh – arduino-cli helpers for the mc-loom-sim lessons.
#
# Source it (". lib/loom.sh"), then:
#   loom_port               print the Mega's serial port, or explain why not
#   loom_port_free PORT     fail, and say what to do, if something else has the port
#   loom_compile DIR        compile a sketch folder for the Mega
#   loom_upload DIR         compile, then upload to the Mega
#   loom_monitor_cmd        print the serial-monitor command to type in a second terminal
#
# Override any of these before sourcing, or export them:
#   LOOM_PORT      skip detection and use this port, e.g. /dev/cu.usbmodem1101
#   LOOM_FQBN      board name for arduino-cli (default: Mega 2560)
#   LOOM_BAUD      serial speed (default 115200)
#   LOOM_DEV_DIR   where to look for ports (default /dev; the tests change it)
#
# Safe to source more than once. Works in macOS's built-in bash 3.2 and in zsh.

LOOM_FQBN="${LOOM_FQBN:-arduino:avr:mega:cpu=atmega2560}"
LOOM_BAUD="${LOOM_BAUD:-115200}"
LOOM_DEV_DIR="${LOOM_DEV_DIR:-/dev}"

# A genuine Mega (ATmega16U2 USB chip) shows up as cu.usbmodem*; clones with a
# CH340 chip show up as cu.usbserial* or cu.wchusbserial*. On Linux they are
# ttyACM* and ttyUSB*.
loom_port() {
  if [ -n "${LOOM_PORT:-}" ]; then
    echo "$LOOM_PORT"
    return 0
  fi
  local found="" count=0 f
  # zsh (the macOS login shell) aborts on a glob that matches nothing; make it act like bash.
  if [ -n "${ZSH_VERSION:-}" ]; then setopt local_options null_glob; fi
  for f in "$LOOM_DEV_DIR"/cu.usbmodem* "$LOOM_DEV_DIR"/cu.usbserial* "$LOOM_DEV_DIR"/cu.wchusbserial* \
    "$LOOM_DEV_DIR"/ttyACM* "$LOOM_DEV_DIR"/ttyUSB*; do
    [ -e "$f" ] || continue   # an unmatched glob stays as literal text
    found="$found$f
"
    count=$((count + 1))
  done
  if [ "$count" -eq 0 ]; then
    echo "No board found. Is the Mega plugged in? (looked for cu.usbmodem*, cu.usbserial*, cu.wchusbserial*, ttyACM*, ttyUSB* in $LOOM_DEV_DIR)" >&2
    return 1
  fi
  if [ "$count" -gt 1 ]; then
    echo "More than one board found:" >&2
    printf '%s' "$found" | sed 's/^/  /' >&2
    echo "Pick one with: export LOOM_PORT=/dev/… (one of the names above)" >&2
    return 1
  fi
  printf '%s' "$found"
}

# Only one program can have the port. Left to find out for itself, the upload prints
# "Resource busy" and can hang, so look first.
loom_port_free() { # port
  lsof "$1" >/dev/null 2>&1 || return 0
  echo "Something's already using $1, most likely the monitor. Click on the monitor window, press Ctrl-C to stop it, then try again." >&2
  return 1
}

loom_compile() { # sketch_dir
  arduino-cli compile --fqbn "$LOOM_FQBN" "$1"
}

loom_upload() { # sketch_dir
  local port
  port="$(loom_port)" || return 1
  loom_port_free "$port" || return 1
  loom_compile "$1" || return 1
  arduino-cli upload -p "$port" --fqbn "$LOOM_FQBN" "$1"
}

loom_monitor_cmd() {
  local port
  port="$(loom_port)" || return 1
  echo "arduino-cli monitor -p $port --config baudrate=$LOOM_BAUD"
}
