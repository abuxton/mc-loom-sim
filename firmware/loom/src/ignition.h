// The ignition: decides whether the bike is on. Plain C++, no pins, so it can be
// tested on the Mac. It's told what the lock says and doesn't care what kind of
// lock it is, so Day 12 can swap the key for an RFID tag.
#pragma once
#include <stdint.h>

enum class State : uint8_t { Off, IgnitionOn };    // CRANKING and RUNNING arrive on Day 8

class Ignition {
 public:
  // Call every loop. Returns true once, when the state changes.
  bool update(bool lockOn, uint32_t now);
  State state() const { return state_; }
  bool railOn() const { return state_ != State::Off; }   // should the IGN relay be on?

 private:
  State state_ = State::Off;
  bool lastLock_ = false;
  uint32_t movedAt_ = 0;             // when the lock last changed its mind
};
