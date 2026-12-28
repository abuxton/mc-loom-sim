// mc-loom-sim: the loom controller, playing the part of a mo.unit.
//
// One firmware that grows a module a day. This file only joins them up. Each
// module lives in src/. Day 3 added the ignition: key -> LOCK -> IGN relay. Day 4 adds
// the handlebar buttons, and AUX2 (the heated grips) as the first thing one works.
// A teaching model at 5V, not a wiring guide for a real bike.
#include "src/aux2.h"
#include "src/console.h"
#include "src/ignition.h"
#include "src/inputs.h"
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
  inputsBegin();
  aux2Begin();
  consoleBegin();
}

// What each button does. Most of them are waiting for their own day.
static void onButton(Input input, Event event) {
  if (input == Input::Aux2 && event == Event::Down && ignition.railOn()) aux2Set(!aux2IsOn());
}

void loop() {
  if (ignition.update(lockOn(), millis())) {
    relaySet(Relay::Ign, ignition.railOn());
    if (!ignition.railOn()) aux2Set(false);          // key out, grips off
    consoleIgnitionChanged(ignition);
  }
  for (uint8_t i = 0; i < INPUT_COUNT; i++) {
    Input input = static_cast<Input>(i);
    Event event = inputUpdate(input, millis());
    if (event == Event::None) continue;
    onButton(input, event);
    consoleButton(input, event);
  }
  consoleUpdate(ignition);
}
