#include "set_command.h"
#include "words.h"

bool cancelAllowed(uint8_t seconds) {
  return seconds == 0 || seconds == 10 || seconds == 20 || seconds == 30;
}

bool parseSetCancel(const char *line, uint8_t &seconds) {
  if (!takeWord(line, "set") || !takeWord(line, "cancel")) return false;
  static const struct { const char *word; uint8_t seconds; } CHOICES[] = {
    {"off", 0}, {"10", 10}, {"20", 20}, {"30", 30},
  };
  for (const auto &choice : CHOICES) {
    if (strcmp(line, choice.word) != 0) continue;
    seconds = choice.seconds;
    return true;
  }
  return false;
}
