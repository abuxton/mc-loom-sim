// Every pin the controller uses. Must match docs/wiring/pin-map.md.
#pragma once
#include <stdint.h>

const uint8_t PIN_LOCK = 22;         // key switch: HIGH = key on (10k pull-down to earth)
const uint8_t PIN_AUX2_OUT = 6;      // the "heated grips" LED, straight from the pin
const uint8_t PIN_TELL_TURN = 7;       // the green indicator tell-tale, straight from the pin

// Handlebar buttons, each one between its pin and earth: LOW = pressed.
enum class Input : uint8_t { Left, Right, Light, Start, Horn, Aux2 };
const uint8_t INPUT_COUNT = 6;
const uint8_t INPUT_PINS[INPUT_COUNT] = {23, 24, 25, 26, 27, 32};

// Relay board, IN1 to IN8. Active LOW: LOW = relay on.
enum class Relay : uint8_t { Ign, Starter, Low, High, TurnL, TurnR, Brake, Horn };
const uint8_t RELAY_COUNT = 8;
const uint8_t RELAY_PINS[RELAY_COUNT] = {40, 41, 42, 43, 44, 45, 46, 47};
