#include <Arduino.h>
#include "inputs.h"

// What the console's pretending: nothing, down until told, or down for a while.
enum class Pretend : uint8_t { No, Down, Timed };

static Button buttons[INPUT_COUNT];
static Pretend pretend[INPUT_COUNT];
static uint32_t since[INPUT_COUNT];
static uint16_t lasts[INPUT_COUNT];

void inputsBegin() {
  for (uint8_t i = 0; i < INPUT_COUNT; i++) pinMode(INPUT_PINS[i], INPUT_PULLUP);
}

Event inputUpdate(Input input, uint32_t now) {
  uint8_t i = static_cast<uint8_t>(input);
  if (pretend[i] == Pretend::Timed && now - since[i] >= lasts[i]) pretend[i] = Pretend::No;
  bool down = digitalRead(INPUT_PINS[i]) == LOW || pretend[i] != Pretend::No;
  return buttons[i].update(down, now);
}

bool inputIsDown(Input input) {
  return buttons[static_cast<uint8_t>(input)].isDown();
}

void inputPress(Input input, uint16_t ms, uint32_t now) {
  uint8_t i = static_cast<uint8_t>(input);
  pretend[i] = ms > 0 ? Pretend::Timed : Pretend::Down;
  since[i] = now;
  lasts[i] = ms;
}

void inputRelease(Input input) {
  pretend[static_cast<uint8_t>(input)] = Pretend::No;
}
