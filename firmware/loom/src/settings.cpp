#include <EEPROM.h>
#include "config.h"
#include "set_command.h"
#include "settings.h"

const int CANCEL_AT = 0;             // its place in the EEPROM. Add new ones after it, never before

static uint8_t cancelSeconds = CANCEL_DEFAULT_S;

void settingsBegin() {
  uint8_t saved = EEPROM.read(CANCEL_AT);            // 255 if nothing's ever been saved
  if (cancelAllowed(saved)) cancelSeconds = saved;
}

uint8_t settingsCancelSeconds() {
  return cancelSeconds;
}

void settingsSetCancelSeconds(uint8_t seconds) {
  if (!cancelAllowed(seconds)) return;
  cancelSeconds = seconds;
  EEPROM.update(CANCEL_AT, seconds);                 // only writes if it's changed: EEPROM wears out
}
