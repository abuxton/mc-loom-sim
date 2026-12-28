// Settings shared by the modules.
#pragma once
#include <stdint.h>

#define LOOM_VERSION "day 4"

const uint32_t DEBOUNCE_MS = 30;     // an input must hold still this long to count

// How long a button's down decides what you meant by it.
const uint32_t TAP_MS = 250;         // shorter than this is a tap
const uint32_t HOLD_MS = 1000;       // this long or longer is a hold. In between is a press
const uint32_t DOUBLE_MS = 400;      // two taps with no more than this between them are a double
