// mc-loom-sim: the loom controller, playing the part of a mo.unit.
//
// One firmware that grows a module a day. This file only joins them up. Each
// module lives in src/. Day 3 added the ignition: key -> LOCK -> IGN relay. Day 4 added
// the handlebar buttons and AUX2, the heated grips. Day 5 adds indicators and hazards.
// A teaching model at 5V, not a wiring guide for a real bike.
#include "src/aux2.h"
#include "src/console.h"
#include "src/ignition.h"
#include "src/indicators.h"
#include "src/inputs.h"
#include "src/pins.h"
#include "src/relays.h"
#include "src/settings.h"

static Ignition ignition;
static Indicators indicators;

// Where the lock signal comes from. Day 12 swaps this for the RFID reader.
static bool lockOn() {
  return digitalRead(PIN_LOCK) == HIGH;
}

void setup() {
  relaysBegin();                     // first, so nothing clicks on at power-up
  pinMode(PIN_LOCK, INPUT);          // no INPUT_PULLUP: the 10k resistor holds it LOW
  pinMode(PIN_TELL_TURN, OUTPUT);
  inputsBegin();
  aux2Begin();
  settingsBegin();
  consoleBegin();
}

// What each button does. The rest of them are waiting for their own day.
static void onButton(Input input, Event event) {
  if (!ignition.railOn()) return;
  uint32_t cancelMs = settingsCancelSeconds() * 1000UL;
  switch (input) {
    case Input::Left:  indicators.button(Turn::Left, event, millis(), cancelMs); break;
    case Input::Right: indicators.button(Turn::Right, event, millis(), cancelMs); break;
    case Input::Aux2:  if (event == Event::Down) aux2Set(!aux2IsOn()); break;
    default: break;
  }
}

// Both relays and the tell-tale work from the same answer, so they can't get out of step.
static void updateIndicators() {
  uint32_t now = millis();
  if (indicators.update(inputIsDown(Input::Left), inputIsDown(Input::Right), ignition.railOn(), now)) {
    consoleIndicatorsChanged(indicators);
  }
  bool left = indicators.leftLit(now), right = indicators.rightLit(now);
  relaySet(Relay::TurnL, left);
  relaySet(Relay::TurnR, right);
  digitalWrite(PIN_TELL_TURN, left || right ? HIGH : LOW);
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
  updateIndicators();
  consoleUpdate(ignition, indicators);
}
