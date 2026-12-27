// mc-loom-sim: the loom controller, playing the part of a mo.unit.
//
// One firmware that grows a module a day. This file only joins them up. Each
// module lives in src/. Day 3 adds the ignition: key -> LOCK -> IGN relay.
// A teaching model at 5V, not a wiring guide for a real bike.
#include "src/console.h"
#include "src/ignition.h"
#include "src/pins.h"
#include "src/relays.h"

static Ignition ignition;

// Where the lock signal comes from. Day 12 swaps this for the RFID reader.
static bool lockOn() {
  return digitalRead(PIN_LOCK) == HIGH;
}

void setup() {
  relaysBegin();                     // first, so nothing clicks on at power-up
  pinMode(PIN_LOCK, INPUT);          // no INPUT_PULLUP: the 10k resistor holds it LOW
  consoleBegin();
}

void loop() {
  if (ignition.update(lockOn(), millis())) {
    relaySet(Relay::Ign, ignition.railOn());
    consoleIgnitionChanged(ignition);
  }
  consoleUpdate(ignition);
}
