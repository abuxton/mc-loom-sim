#include "button.h"
#include "config.h"

Event Button::update(bool down, uint32_t now) {
  if (down != last_) {               // moved, or still bouncing: start timing again
    last_ = down;
    movedAt_ = now;
    return Event::None;
  }
  if (down == down_) {               // nothing new, but has it been down long enough?
    if (down_ && !held_ && now - pressedAt_ >= HOLD_MS) {
      held_ = true;
      return Event::Hold;
    }
    return Event::None;
  }
  if (now - movedAt_ < DEBOUNCE_MS) return Event::None;

  down_ = down;
  if (down_) {
    pressedAt_ = movedAt_;           // when it really moved, not when we were sure
    second_ = tapped_ && pressedAt_ - releasedAt_ <= DOUBLE_MS;
    tapped_ = held_ = false;
    return Event::Down;
  }

  releasedAt_ = movedAt_;
  if (held_) return Event::None;
  uint32_t length = releasedAt_ - pressedAt_;
  if (length >= HOLD_MS) return Event::Hold;         // let go just as it got there
  if (length >= TAP_MS) return Event::Press;
  if (second_) return Event::Double;
  tapped_ = true;
  return Event::Tap;
}
