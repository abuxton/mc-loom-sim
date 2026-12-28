// One push button: takes out the bounce, then says what you meant by it. Plain C++,
// no pins, so it can be tested on the Mac.
#pragma once
#include <stdint.h>

enum class Event : uint8_t {
  None,
  Down,      // just pressed: every press starts with this
  Tap,       // let go inside TAP_MS
  Press,     // let go between TAP_MS and HOLD_MS
  Hold,      // reached HOLD_MS and still down. Letting go says nothing more
  Double     // a second tap, inside DOUBLE_MS of the first
};

class Button {
 public:
  // Call every loop with what the pin says right now. Returns each event once.
  Event update(bool down, uint32_t now);
  bool isDown() const { return down_; }              // with the bounce taken out

 private:
  bool last_ = false;                // the last raw reading, bounce and all
  bool down_ = false;                // what we believe, once it's settled
  bool held_ = false;                // already said Hold for this press
  bool tapped_ = false;              // the last thing was a tap, so a double's possible
  bool second_ = false;              // this press began soon enough after a tap
  uint32_t movedAt_ = 0;             // when the raw reading last changed
  uint32_t pressedAt_ = 0;
  uint32_t releasedAt_ = 0;
};
