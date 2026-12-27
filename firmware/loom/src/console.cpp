#include <Arduino.h>
#include "config.h"
#include "console.h"
#include "line_reader.h"
#include "relays.h"

static LineReader reader;

static void printVersion() {
  Serial.println(F("mc-loom-sim " LOOM_VERSION));
}

static void printHelp() {
  Serial.println(F("help     this list"));
  Serial.println(F("status   what the loom is doing"));
  Serial.println(F("version  which day's firmware this is"));
}

static void printStatus(const Ignition &ignition) {
  Serial.print(F("state  "));
  Serial.println(ignition.state() == State::Off ? F("OFF") : F("IGN"));
  Serial.print(F("in     LOCK="));
  Serial.println(digitalRead(PIN_LOCK) == HIGH ? 1 : 0);
  Serial.print(F("out    IGN="));
  Serial.println(relayIsOn(Relay::Ign) ? 1 : 0);
}

void consoleBegin() {
  Serial.begin(115200);
  printVersion();
  Serial.println(F("type help for the commands"));
}

void consoleIgnitionChanged(const Ignition &ignition) {
  Serial.println(ignition.railOn() ? F("ignition on") : F("ignition off"));
}

void consoleUpdate(const Ignition &ignition) {
  while (Serial.available() > 0) {
    if (!reader.feed(static_cast<char>(Serial.read()))) continue;
    const char *cmd = reader.line();
    if (strcmp(cmd, "help") == 0) printHelp();
    else if (strcmp(cmd, "status") == 0) printStatus(ignition);
    else if (strcmp(cmd, "version") == 0) printVersion();
    else {
      Serial.print(F("don't know '"));
      Serial.print(cmd);
      Serial.println(F("'. Try help"));
    }
  }
}
