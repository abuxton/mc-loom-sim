// Collects typed characters into one command per line, without ever waiting.
#pragma once
#include <stdint.h>

const uint8_t LINE_MAX_CHARS = 40;

class LineReader {
 public:
  // Give it each character as it arrives. Returns true when a command is ready in line().
  bool feed(char c) {
    if (c == '\n' || c == '\r') {
      while (length_ > 0 && text_[length_ - 1] == ' ') length_--;
      bool ready = length_ > 0 && !tooLong_;
      text_[ready ? length_ : 0] = 0;
      length_ = 0;
      tooLong_ = false;
      return ready;
    }
    if (c == ' ' && length_ == 0) return false;
    if (length_ < LINE_MAX_CHARS) text_[length_++] = c;
    else tooLong_ = true;
    return false;
  }
  const char *line() const { return text_; }

 private:
  char text_[LINE_MAX_CHARS + 1] = "";
  uint8_t length_ = 0;
  bool tooLong_ = false;
};
