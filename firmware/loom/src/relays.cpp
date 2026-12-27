#include <Arduino.h>
#include "relays.h"

void relaysBegin() {
  for (uint8_t i = 0; i < RELAY_COUNT; i++) {
    // HIGH first, then OUTPUT. The other way round, the pin is LOW for a moment
    // and every relay clicks on at power-up.
    digitalWrite(RELAY_PINS[i], HIGH);
    pinMode(RELAY_PINS[i], OUTPUT);
  }
}

void relaySet(Relay relay, bool on) {
  digitalWrite(RELAY_PINS[static_cast<uint8_t>(relay)], on ? LOW : HIGH);
}

bool relayIsOn(Relay relay) {
  return digitalRead(RELAY_PINS[static_cast<uint8_t>(relay)]) == LOW;
}
