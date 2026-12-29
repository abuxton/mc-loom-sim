// Reads "set cancel 20" and "set cancel off". Plain C++, no pins.
#pragma once
#include <stdint.h>

bool cancelAllowed(uint8_t seconds);                          // 0 (off), 10, 20 or 30
bool parseSetCancel(const char *line, uint8_t &seconds);      // false if it doesn't make sense
