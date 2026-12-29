// The serial console: type a command, get an answer. It gains commands as the days go on.
#pragma once
#include "button.h"
#include "ignition.h"
#include "indicators.h"
#include "pins.h"

void consoleBegin();
void consoleUpdate(const Ignition &ignition, const Indicators &indicators);   // call every loop
void consoleIgnitionChanged(const Ignition &ignition);    // say so when the key turns
void consoleIndicatorsChanged(const Indicators &indicators);
void consoleButton(Input input, Event event);             // say what a button did
