#!/usr/bin/env bash
# Tiny assert helpers for the shell tests. Source it, assert, then call t_summary.
# Compatible with macOS's built-in bash 3.2.

T_PASS=0
T_FAIL=0

_t_ok()   { T_PASS=$((T_PASS + 1)); }
_t_fail() { T_FAIL=$((T_FAIL + 1)); echo "FAIL: $1" >&2; [ -n "${2:-}" ] && printf '      %s\n' "$2" >&2; }

assert_contains() { # haystack needle msg
  case "$1" in *"$2"*) _t_ok ;; *) _t_fail "$3" "expected to find: $2" ;; esac
}

assert_not_contains() { # haystack needle msg
  case "$1" in *"$2"*) _t_fail "$3" "did not expect: $2" ;; *) _t_ok ;; esac
}

assert_eq() { # actual expected msg
  if [ "$1" = "$2" ]; then _t_ok; else _t_fail "$3" "expected '$2', got '$1'"; fi
}

assert_file_absent() { # path msg
  if [ -e "$1" ]; then _t_fail "$2" "file exists: $1"; else _t_ok; fi
}

assert_file_present() { # path msg
  if [ -e "$1" ]; then _t_ok; else _t_fail "$2" "file missing: $1"; fi
}

t_summary() {
  echo "$(basename "$0"): $T_PASS passed, $T_FAIL failed"
  [ "$T_FAIL" -eq 0 ] || exit 1
  exit 0
}
