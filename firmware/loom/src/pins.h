// Every pin the controller uses. Must match docs/wiring/pin-map.md.
#pragma once
#include <stdint.h>

const uint8_t PIN_LOCK = 22;         // key switch: HIGH = key on (10k pull-down to earth)

// Relay board, IN1 to IN8. Active LOW: LOW = relay on.
enum class Relay : uint8_t { Ign, Starter, Low, High, TurnL, TurnR, Brake, Horn };
const uint8_t RELAY_COUNT = 8;
const uint8_t RELAY_PINS[RELAY_COUNT] = {40, 41, 42, 43, 44, 45, 46, 47};
