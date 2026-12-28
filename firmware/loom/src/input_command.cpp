#include <string.h>
#include "input_command.h"

static const char *const NAMES[INPUT_COUNT] = {"left", "right", "light", "start", "horn", "aux2"};

const char *inputName(Input input) {
  return NAMES[static_cast<uint8_t>(input)];
}

// Is this the next word? If so, step past it and any spaces after it.
static bool take(const char *&at, const char *word) {
  size_t n = strlen(word);
  if (strncmp(at, word, n) != 0 || (at[n] != ' ' && at[n] != 0)) return false;
  at += n;
  while (*at == ' ') at++;
  return true;
}

bool parseInputCommand(const char *line, InputCommand &out) {
  if (take(line, "press")) out.down = true;
  else if (take(line, "release")) out.down = false;
  else return false;

  uint8_t i = 0;
  while (i < INPUT_COUNT && !take(line, NAMES[i])) i++;
  if (i == INPUT_COUNT) return false;
  out.input = static_cast<Input>(i);
  out.ms = 0;
  if (*line == 0) return true;
  if (!out.down) return false;       // only a press can have a time

  uint32_t ms = 0;
  for (; *line; line++) {
    if (*line < '0' || *line > '9') return false;
    ms = ms * 10 + (*line - '0');
    if (ms > PRESS_MAX_MS) return false;
  }
  out.ms = static_cast<uint16_t>(ms);
  return ms > 0;
}
