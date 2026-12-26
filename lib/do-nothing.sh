#!/usr/bin/env bash
# do-nothing.sh – the lesson engine: a tiny "do-nothing scripting" framework.
#
# A do-nothing script lists every step of a procedure in order. Each step
# explains itself and shows the exact command. You choose whether the script
# runs it, or whether you type it yourself. Nothing happens unless you say so.
#
# A lesson sources this file, defines its steps in dn_steps, then calls
# `dn_main "$@"`. `./do-nothing/do-nothing new` writes that wrapper for you.
#
# Step types:
#   explain "Title" "Text"               read-only: just teaches something
#   manual  "Title" "Instructions"       something YOU do by hand (plug in USB)
#   cmd     "Title" "Why" "command"      a command you can run, skip or copy
#   ask     VAR "Title" "Text" [default] a value for later steps to use as $VAR
#   guide   "URL" ["Title"] ["Why"]      open a web page beside the terminal
#
# Helpers for building commands:
#   $(show_and_run "python3" file.py)    print a lesson file, then run it
#   $(dn_q "$VAR")                       quote an `ask` answer safely
#
# Settings a lesson can make: DN_TITLE (its name), DN_DESC (what it covers,
# shown in --help) and DN_DONE (the last line, when every step is finished).
#
# Run a lesson with --help for its modes and keys.
# Compatible with macOS's built-in bash 3.2.
#
# Copied from do-nothing/do-nothing.sh in
# https://github.com/abuxton/do-nothing-scripting-template (0.2.0). To update it,
# copy the newer file over this one, then add back this note and the shellcheck line.
# Grew out of https://github.com/abuxton/pihut-advent.

# shellcheck disable=SC2059  # printf formats hold only our own colour codes
set -u

DN_MODE="step"
DN_FROM=1
DN_N=0
DN_TITLE="${DN_TITLE:-Do-nothing script}"

if [ -t 1 ]; then
  DN_BOLD=$'\033[1m'; DN_DIM=$'\033[2m'; DN_RST=$'\033[0m'
  DN_C_STEP=$'\033[1;36m'; DN_C_CMD=$'\033[1;33m'; DN_C_OK=$'\033[1;32m'; DN_C_ERR=$'\033[1;31m'; DN_C_MAN=$'\033[1;35m'
else
  DN_BOLD=""; DN_DIM=""; DN_RST=""; DN_C_STEP=""; DN_C_CMD=""; DN_C_OK=""; DN_C_ERR=""; DN_C_MAN=""
fi

# A lesson sets LESSON to its own folder, then moves to the project root. From
# here on LESSON is relative to the root, so commands stay short and copyable.
LESSON="${LESSON:-.}"
LESSON="${LESSON#"$PWD"/}"
DN_NAME="$(basename "$0")"
[ "$LESSON" != "." ] && DN_NAME="$LESSON/$DN_NAME"

# One-line usage, printed for mistakes (to stderr) and at the top of --help.
dn_usage() {
  echo "Usage: ./$DN_NAME [--list | --dry-run | --step] [--from N] [--help]"
}

# Count the script's steps without showing anything.
dn_count() {
  local saved="$DN_MODE"
  DN_MODE="count"; DN_N=0
  dn_steps
  DN_TOTAL=$DN_N
  DN_MODE="$saved"; DN_N=0
}

# Full help: what this script is, how to run it, what the keys do.
dn_help() {
  dn_count
  echo "${DN_BOLD}${DN_TITLE}${DN_RST}  (${DN_TOTAL} steps)"
  [ -n "${DN_DESC:-}" ] && { echo; _dn_text "$DN_DESC" | sed 's/^   //'; }
  cat <<EOF

$(dn_usage)

${DN_BOLD}Modes${DN_RST}
  -l, --list              Print the numbered steps in execution order, then exit.
  -n, --dry-run, --noexec Show every step's explanation and command. Runs nothing
                          and doesn't wait for input.
  -s, --step              (default) Walk through one step at a time. Commands run
                          only when you press [r].
  -f, --from N            Start at step N (1-${DN_TOTAL}). Works with --step and --dry-run.
  -h, --help              Show this help.

${DN_BOLD}Step kinds${DN_RST}
  [explain]  Something to read.           Keys: Enter = continue, q = quit
  [manual]   Something you do by hand.    Keys: Enter = done, q = quit
  [ask]      A value later steps need.    Type it, or Enter for the default.
  [command]  A shell command, shown first. Keys:
               r  run it here and show the output
               m  you type it yourself in another terminal, then press Enter
               s  skip it
               h  show these keys
               q  quit (prints the --from N to resume)

${DN_BOLD}Examples${DN_RST}
  ./$DN_NAME --list
  ./$DN_NAME --dry-run | less -R
  ./$DN_NAME --from 2

Commands run from the project's top folder: $PWD
They run with bash, so your zsh aliases don't affect them. If you type a
command yourself with [m], your own shell's aliases apply.
EOF
}

_dn_die() { # message
  echo "${DN_C_ERR}$DN_NAME: $1${DN_RST}" >&2
  dn_usage >&2
  echo "Try: ./$DN_NAME --help" >&2
  exit 2
}

dn_parse() {
  while [ $# -gt 0 ]; do
    case "$1" in
      -l|--list)                  DN_MODE="list" ;;
      -n|--dry-run|--dryrun|--noexec) DN_MODE="dry" ;;
      -s|--step)                  DN_MODE="step" ;;
      -f|--from)
        [ $# -ge 2 ] || _dn_die "--from needs a step number"
        shift; DN_FROM="$1" ;;
      --from=*)                   DN_FROM="${1#--from=}" ;;
      -h|--help|help)             DN_MODE="help" ;;
      *) _dn_die "unknown option '$1'" ;;
    esac
    shift
  done
  case "$DN_FROM" in ''|*[!0-9]*) _dn_die "--from must be a whole number, got '$DN_FROM'" ;; esac
}

# Returns 0 if the current step should be shown in full, 1 if it should be skipped.
_dn_begin() { # kind title
  DN_N=$((DN_N + 1))
  [ "$DN_MODE" = "count" ] && return 1
  if [ "$DN_MODE" = "list" ]; then
    printf "%3d. %-10s %s\n" "$DN_N" "[$1]" "$2"
    return 1
  fi
  [ "$DN_N" -lt "$DN_FROM" ] && return 1
  echo
  echo "${DN_C_STEP}━━ Step $DN_N: $2 ${DN_RST}${DN_DIM}[$1]${DN_RST}"
  return 0
}

_dn_text() { printf "%s\n" "$1" | fold -s -w 78 | sed 's/^/   /'; }

_dn_pause() { # prompt
  [ "$DN_MODE" = "dry" ] && return 0
  local a
  printf "\n   %s" "$1"
  read -r a || exit 1
  case "$a" in q|Q) echo "   Stopped at step $DN_N. Resume with: --from $DN_N"; exit 0 ;; esac
}

explain() { # title text
  _dn_begin "explain" "$1" || return 0
  _dn_text "$2"
  _dn_pause "${DN_DIM}[Enter] continue  [q] quit${DN_RST} "
}

manual() { # title instructions
  _dn_begin "manual" "$1" || return 0
  echo "   ${DN_C_MAN}✋ You do this by hand:${DN_RST}"
  _dn_text "$2"
  _dn_pause "${DN_DIM}[Enter] when done  [q] quit${DN_RST} "
}

ask() { # var title text [default]
  # Later steps need the answer, so --from still asks the questions it passes.
  local from="$DN_FROM" answer="" default="${4:-}"
  DN_FROM=1
  if ! _dn_begin "ask" "$2"; then
    DN_FROM="$from"
    printf -v "$1" '%s' "${default:-<$1>}"
    return 0
  fi
  DN_FROM="$from"
  _dn_text "$3"
  if [ "$DN_MODE" = "dry" ]; then
    printf -v "$1" '%s' "${default:-<$1>}"
    echo "   ${DN_DIM}(dry-run: using ${default:-<$1>})${DN_RST}"
    return 0
  fi
  while [ -z "$answer" ]; do
    printf "\n   %s" "${DN_DIM}${default:+[Enter] for $default  }>${DN_RST} "
    read -r answer || exit 1
    answer="${answer:-$default}"
  done
  printf -v "$1" '%s' "$answer"
}

# Quote a value so it is safe inside a command, whatever was typed.
dn_q() { # value
  if [ "$DN_MODE" = "step" ]; then printf '%q' "$1"; else printf '%s' "$1"; fi
}

# Build a command that prints one of the lesson's files, then runs it.
show_and_run() { # runner file [arguments]
  local runner="$1" file="$LESSON/$2"
  shift 2
  printf '%s' "cat $file; echo '--- running ---'; $runner $file${*:+ $*}"
}

cmd() { # title why command
  _dn_begin "command" "$1" || return 0
  _dn_text "$2"
  echo
  echo "   ${DN_C_CMD}\$ $3${DN_RST}"
  [ "$DN_MODE" = "dry" ] && { echo "   ${DN_DIM}(dry-run: not executed)${DN_RST}"; return 0; }

  local a rc
  while true; do
    printf "\n   ${DN_DIM}[r] run  [m] type it myself  [s] skip  [h] help  [q] quit${DN_RST} "
    read -r a || exit 1
    case "$a" in
      r|R)
        echo "   ${DN_DIM}── output ──${DN_RST}"
        # Ctrl+C should stop the command, not the lesson.
        trap ':' INT
        bash -c "$3"
        rc=$?
        trap - INT
        echo "   ${DN_DIM}────────────${DN_RST}"
        if [ "$rc" -eq 0 ]; then
          echo "   ${DN_C_OK}✔ done${DN_RST}"
        elif [ "$rc" -eq 130 ]; then
          echo "   ${DN_C_OK}✔ stopped with Ctrl+C${DN_RST}"
        else
          echo "   ${DN_C_ERR}✘ exited with $rc${DN_RST}"
          printf "   ${DN_DIM}[Enter] carry on  [q] quit${DN_RST} "
          read -r a || exit 1
          case "$a" in q|Q) echo "   Resume with: --from $DN_N"; exit 1 ;; esac
        fi
        return 0 ;;
      m|M) _dn_pause "${DN_DIM}Type it in another terminal, then [Enter]  [q] quit${DN_RST} "; return 0 ;;
      s|S) echo "   ${DN_DIM}skipped${DN_RST}"; return 0 ;;
      h|H|\?)
        echo "   r = run the command here and show its output"
        echo "   m = you type it yourself in another terminal; press Enter when done"
        echo "   s = skip this step"
        echo "   q = quit; rerun with --from $DN_N to come back here" ;;
      q|Q) echo "   Stopped at step $DN_N. Resume with: --from $DN_N"; exit 0 ;;
    esac
  done
}

# A ready-made first step: open a web page, because diagrams and photos are
# easier to follow in a browser than in any terminal.
guide() { # url [title] [why]
  local opener="open"
  command -v open >/dev/null 2>&1 || opener="xdg-open"
  cmd "${2:-Open the guide}" \
"${3:-The guide has the pictures and diagrams. Keep it open beside the terminal and use it alongside these steps.}" \
"$opener '$1'"
}

dn_main() { # "$@" – call after defining DN_TITLE and a dn_steps function
  DN_TITLE="${DN_TITLE:-Do-nothing script}"
  dn_parse "$@"
  [ "$DN_MODE" = "help" ] && { dn_help; exit 0; }
  dn_count
  [ "$DN_FROM" -ge 1 ] && [ "$DN_FROM" -le "$DN_TOTAL" ] || _dn_die "--from must be between 1 and $DN_TOTAL"
  case "$DN_MODE" in
    list) echo "${DN_BOLD}$DN_TITLE – execution order${DN_RST}" ;;
    dry)  echo "${DN_BOLD}$DN_TITLE – DRY RUN (nothing will be executed)${DN_RST}" ;;
    step) echo "${DN_BOLD}$DN_TITLE – stepped mode${DN_RST}"
          echo "${DN_DIM}Each command waits for you. Nothing runs unless you press [r].${DN_RST}"
          echo "${DN_DIM}Typing commands yourself? Do it from: $PWD${DN_RST}" ;;
  esac
  dn_steps
  [ "$DN_MODE" = "list" ] || { echo; echo "${DN_C_OK}${DN_DONE:-✔ All steps finished.}${DN_RST}"; }
}
