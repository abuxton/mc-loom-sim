// Settings shared by the modules.
#pragma once
#include <stdint.h>

#define LOOM_VERSION "day 5"

const uint32_t DEBOUNCE_MS = 30;     // an input must hold still this long to count

// How long a button's down decides what you meant by it.
const uint32_t TAP_MS = 250;         // shorter than this is a tap
const uint32_t HOLD_MS = 1000;       // this long or longer is a hold. In between is a press
const uint32_t DOUBLE_MS = 400;      // two taps with no more than this between them are a double

// The flasher. UK rules say 60 to 120 flashes a minute. This is 90, on for half of each one.
const uint32_t FLASH_ON_MS = 333;
const uint32_t FLASH_MS = 666;
const uint32_t LANE_CHANGE_FLASHES = 3;
const uint32_t HAZARD_MS = 2000;     // left and right held together this long
const uint8_t CANCEL_DEFAULT_S = 20; // until you type set cancel
