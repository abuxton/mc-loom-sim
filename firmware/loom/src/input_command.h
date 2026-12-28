// Reads "press left", "press left 100" and "release left". Plain C++, no pins.
#pragma once
#include "pins.h"

const uint16_t PRESS_MAX_MS = 60000;

struct InputCommand {
  Input input;
  bool down;                         // press or release
  uint16_t ms;                       // let go by itself after this long. 0 = stay down
};

const char *inputName(Input input);
bool parseInputCommand(const char *line, InputCommand &out);   // false if it doesn't make sense
