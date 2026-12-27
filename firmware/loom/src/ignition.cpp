#include "ignition.h"
#include "config.h"

bool Ignition::update(bool lockOn, uint32_t now) {
  if (lockOn != lastLock_) {         // moved, or still bouncing: start timing again
    lastLock_ = lockOn;
    movedAt_ = now;
    return false;
  }
  if (lockOn == railOn()) return false;
  if (now - movedAt_ < DEBOUNCE_MS) return false;
  state_ = lockOn ? State::IgnitionOn : State::Off;
  return true;
}
