// The handlebar buttons. The only place that knows LOW means pressed.
#pragma once
#include "button.h"
#include "pins.h"

void inputsBegin();
Event inputUpdate(Input input, uint32_t now);        // call every loop, for every input
bool inputIsDown(Input input);

// Pressing one from the console, with no wiring. A real button works as well as this.
void inputPress(Input input, uint16_t ms, uint32_t now);   // ms 0 = until inputRelease
void inputRelease(Input input);
