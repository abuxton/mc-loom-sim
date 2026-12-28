// The spare circuit, our heated grips: an LED straight from the pin, no relay.
#pragma once

void aux2Begin();
void aux2Set(bool on);
bool aux2IsOn();
