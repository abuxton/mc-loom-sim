#include <Arduino.h>
#include "aux2.h"
#include "pins.h"

void aux2Begin() {
  pinMode(PIN_AUX2_OUT, OUTPUT);
}

void aux2Set(bool on) {
  digitalWrite(PIN_AUX2_OUT, on ? HIGH : LOW);
}

bool aux2IsOn() {
  return digitalRead(PIN_AUX2_OUT) == HIGH;
}
