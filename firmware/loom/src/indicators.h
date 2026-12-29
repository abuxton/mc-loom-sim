// The indicators and hazards. Plain C++, no pins, so it can be tested on the Mac.
// It never waits: every loop it's told the time, and works out what should be lit.
#pragma once
#include <stdint.h>
#include "button.h"

enum class Turn : uint8_t { Off, Left, Right, Hazards };

class Indicators {
 public:
  // What the left or right button just did. Only call it with the ignition on.
  // cancelMs is how long a press lasts, or 0 for no auto-cancel.
  void button(Turn side, Event event, uint32_t now, uint32_t cancelMs);

  // Call every loop, after button(). Returns true when turn() has changed since last time.
  bool update(bool leftDown, bool rightDown, bool ignitionOn, uint32_t now);

  Turn turn() const { return turn_; }
  bool leftLit(uint32_t now) const { return turn_ != Turn::Right && lit(now); }
  bool rightLit(uint32_t now) const { return turn_ != Turn::Left && lit(now); }
  bool secondsLeft(uint32_t now, uint32_t &seconds) const;   // false if it won't stop by itself

 private:
  bool lit(uint32_t now) const;
  void start(Turn turn, uint32_t now);
  void stop();
  void watchForHazards(bool leftDown, bool rightDown, bool ignitionOn, uint32_t now);

  Turn turn_ = Turn::Off;
  Turn told_ = Turn::Off;            // what update() last reported
  uint32_t startedAt_ = 0;           // the flashes are counted from here
  uint32_t lastsMs_ = 0;             // stop after this long. 0 = keep going
  bool deciding_ = false;            // this press started it, and we don't know its length yet
  bool together_ = false;            // both buttons have been down, and they're not both up yet
  bool timing_ = false;              // both are down right now
  bool switched_ = false;            // this go has already switched the hazards
  uint32_t togetherAt_ = 0;
};
