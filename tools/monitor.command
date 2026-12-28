#!/usr/bin/env bash
# monitor.command – open the serial monitor, the window for talking to the Mega.
#
# Type ./tools/monitor.command in a second terminal, or `open` it on a Mac and
# it gets a window of its own. Ctrl-C stops it.
cd "$(dirname "$0")/.." || exit 1
. lib/loom.sh

# A window that's opened for you can vanish with its message, so wait.
stop() { # message
  [ -n "$1" ] && echo "$1" >&2
  [ -t 0 ] && read -r -p "Press Enter to close. " _
  exit 1
}

port="$(loom_port)" || stop ""
loom_port_free "$port" || stop ""

echo "This is the monitor. What the Mega says turns up below."
echo "To talk to it, type here and press Enter. Ctrl-C closes it."
echo
arduino-cli monitor -p "$port" --config "baudrate=$LOOM_BAUD"
