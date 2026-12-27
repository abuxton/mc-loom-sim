// The serial console: type a command, get an answer. It gains commands as the days go on.
#pragma once
#include "ignition.h"

void consoleBegin();
void consoleUpdate(const Ignition &ignition);             // call every loop
void consoleIgnitionChanged(const Ignition &ignition);    // say so when the key turns
