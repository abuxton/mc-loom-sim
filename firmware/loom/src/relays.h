// The relay board. The only place that knows LOW means on.
#pragma once
#include "pins.h"

void relaysBegin();                  // everything off: call this first in setup()
void relaySet(Relay relay, bool on);
bool relayIsOn(Relay relay);
