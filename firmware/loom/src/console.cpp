#include <Arduino.h>
#include "aux2.h"
#include "config.h"
#include "console.h"
#include "input_command.h"
#include "inputs.h"
#include "line_reader.h"
#include "relays.h"
#include "set_command.h"
#include "settings.h"

static LineReader reader;

static void printVersion() {
  Serial.println(F("mc-loom-sim " LOOM_VERSION));
}

static void printHelp() {
  Serial.println(F("help                 this list"));
  Serial.println(F("status               what the loom is doing"));
  Serial.println(F("press <button>       hold a button down, no wiring needed"));
  Serial.println(F("press <button> 100   the same, but let go after 100 ms"));
  Serial.println(F("release <button>     let go of it"));
  Serial.println(F("set cancel 20        seconds until a press cancels itself: off, 10, 20 or 30"));
  Serial.println(F("get                  the settings"));
  Serial.println(F("version              which day's firmware this is"));
  Serial.print(F("buttons:"));
  for (uint8_t i = 0; i < INPUT_COUNT; i++) {
    Serial.print(' ');
    Serial.print(inputName(static_cast<Input>(i)));
  }
  Serial.println();
}

static void printSettings() {
  Serial.print(F("cancel "));
  if (settingsCancelSeconds() == 0) Serial.println(F("off"));
  else Serial.println(settingsCancelSeconds());
}

static const __FlashStringHelper *turnName(Turn turn) {
  switch (turn) {
    case Turn::Left:    return F("left");
    case Turn::Right:   return F("right");
    case Turn::Hazards: return F("hazards");
    default:            return F("off");
  }
}

static void printStatus(const Ignition &ignition, const Indicators &indicators) {
  Serial.print(F("state  "));
  Serial.println(ignition.state() == State::Off ? F("OFF") : F("IGN"));
  Serial.print(F("in     LOCK="));
  Serial.print(digitalRead(PIN_LOCK) == HIGH ? 1 : 0);
  for (uint8_t i = 0; i < INPUT_COUNT; i++) {
    Input input = static_cast<Input>(i);
    Serial.print(' ');
    for (const char *c = inputName(input); *c; c++) Serial.print(static_cast<char>(toupper(*c)));
    Serial.print('=');
    Serial.print(inputIsDown(input) ? 1 : 0);
  }
  Serial.println();
  Serial.print(F("out    IGN="));
  Serial.print(relayIsOn(Relay::Ign) ? 1 : 0);
  Serial.print(F(" TURNL="));
  Serial.print(relayIsOn(Relay::TurnL) ? 1 : 0);
  Serial.print(F(" TURNR="));
  Serial.print(relayIsOn(Relay::TurnR) ? 1 : 0);
  Serial.print(F(" AUX2="));
  Serial.println(aux2IsOn() ? 1 : 0);
  Serial.print(F("turn   "));        // the lamps might be between flashes, so say what they're up to
  Serial.print(turnName(indicators.turn()));
  uint32_t seconds;
  if (indicators.secondsLeft(millis(), seconds)) {
    Serial.print(F(", stops in "));
    Serial.print(seconds);
    Serial.print(F(" s"));
  }
  Serial.println();
}

void consoleBegin() {
  Serial.begin(115200);
  printVersion();
  Serial.println(F("type help for the commands"));
}

void consoleIgnitionChanged(const Ignition &ignition) {
  Serial.println(ignition.railOn() ? F("ignition on") : F("ignition off"));
}

void consoleIndicatorsChanged(const Indicators &indicators) {
  Serial.print(F("indicators: "));
  Serial.println(turnName(indicators.turn()));
}

void consoleButton(Input input, Event event) {
  const __FlashStringHelper *what;
  switch (event) {
    case Event::Tap:    what = F(": tap"); break;
    case Event::Press:  what = F(": press"); break;
    case Event::Hold:   what = F(": hold"); break;
    case Event::Double: what = F(": double"); break;
    default: return;                 // Down is for the loom. Saying it too would be twice the noise
  }
  Serial.print(inputName(input));
  Serial.println(what);
}

void consoleUpdate(const Ignition &ignition, const Indicators &indicators) {
  while (Serial.available() > 0) {
    if (!reader.feed(static_cast<char>(Serial.read()))) continue;
    const char *cmd = reader.line();
    InputCommand button;
    uint8_t seconds;
    if (strcmp(cmd, "help") == 0) printHelp();
    else if (strcmp(cmd, "status") == 0) printStatus(ignition, indicators);
    else if (strcmp(cmd, "version") == 0) printVersion();
    else if (strcmp(cmd, "get") == 0) printSettings();
    else if (parseSetCancel(cmd, seconds)) {
      settingsSetCancelSeconds(seconds);
      printSettings();
    }
    else if (parseInputCommand(cmd, button)) {
      if (button.down) inputPress(button.input, button.ms, millis());
      else inputRelease(button.input);
    }
    else {
      Serial.print(F("don't know '"));
      Serial.print(cmd);
      Serial.println(F("'. Try help"));
    }
  }
}
