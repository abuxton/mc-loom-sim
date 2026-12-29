#include "indicators.h"
#include "config.h"

// The whole flasher. How far are we into this flash: the lit half or the dark half?
bool Indicators::lit(uint32_t now) const {
  return turn_ != Turn::Off && (now - startedAt_) % FLASH_MS < FLASH_ON_MS;
}

void Indicators::start(Turn turn, uint32_t now) {
  turn_ = turn;
  startedAt_ = now;
  lastsMs_ = 0;
}

void Indicators::stop() {
  turn_ = Turn::Off;
  deciding_ = false;
}

void Indicators::button(Turn side, Event event, uint32_t now, uint32_t cancelMs) {
  if (together_ || turn_ == Turn::Hazards) return;
  if (event == Event::Down) {
    if (turn_ == side) stop();       // same side again: off
    else {                           // light it now, and decide how long for when they let go
      start(side, now);
      deciding_ = true;
    }
    return;
  }
  if (event == Event::None || !deciding_ || turn_ != side) return;
  deciding_ = false;
  if (event == Event::Hold) return;  // stays on until you say so
  bool tap = event == Event::Tap || event == Event::Double;   // a double is two taps
  lastsMs_ = tap && cancelMs > 0 ? LANE_CHANGE_FLASHES * FLASH_MS : cancelMs;
}

// Left and right together for two seconds switches the hazards on, or off again.
void Indicators::watchForHazards(bool leftDown, bool rightDown, bool ignitionOn, uint32_t now) {
  if (!leftDown && !rightDown) together_ = switched_ = false;
  if (!(leftDown && rightDown)) {
    timing_ = false;
    return;
  }
  if (!timing_) {
    timing_ = together_ = true;
    togetherAt_ = now;
    if (turn_ != Turn::Hazards) stop();   // whichever thumb landed first didn't mean it
  }
  if (switched_ || now - togetherAt_ < HAZARD_MS) return;
  switched_ = true;
  if (turn_ == Turn::Hazards) stop();     // you can always stop them
  else if (ignitionOn) start(Turn::Hazards, now);
}

bool Indicators::update(bool leftDown, bool rightDown, bool ignitionOn, uint32_t now) {
  watchForHazards(leftDown, rightDown, ignitionOn, now);
  bool oneSide = turn_ == Turn::Left || turn_ == Turn::Right;
  if (oneSide && !ignitionOn) stop();     // hazards carry on without the key
  if (lastsMs_ > 0 && turn_ != Turn::Off && now - startedAt_ >= lastsMs_) stop();
  bool changed = turn_ != told_;
  told_ = turn_;
  return changed;
}

bool Indicators::secondsLeft(uint32_t now, uint32_t &seconds) const {
  if (turn_ == Turn::Off || lastsMs_ == 0) return false;
  uint32_t gone = now - startedAt_;
  seconds = gone >= lastsMs_ ? 0 : (lastsMs_ - gone + 999) / 1000;
  return true;
}
