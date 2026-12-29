// Settings that survive being unplugged. They live in the Mega's EEPROM.
#pragma once
#include <stdint.h>

void settingsBegin();
uint8_t settingsCancelSeconds();                     // 0 = auto-cancel off
void settingsSetCancelSeconds(uint8_t seconds);
