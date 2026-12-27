// Host tests for the controller's logic: no Arduino needed. Run with `make test`.
#include <stdio.h>
#include <string.h>

#include "../../firmware/loom/src/config.h"
#include "../../firmware/loom/src/ignition.h"
#include "../../firmware/loom/src/line_reader.h"

static int passed = 0, failed = 0;
#define CHECK(cond) \
  do { if (cond) passed++; else { failed++; printf("FAIL line %d: %s\n", __LINE__, #cond); } } while (0)

static void keyTurnsIgnitionOnAndOff() {
  Ignition ign;
  CHECK(ign.state() == State::Off);
  CHECK(!ign.railOn());
  CHECK(!ign.update(true, 1000));                    // just turned: wait for it to settle
  CHECK(!ign.railOn());
  CHECK(!ign.update(true, 1000 + DEBOUNCE_MS - 1));
  CHECK(ign.update(true, 1000 + DEBOUNCE_MS));       // settled: reports the change once
  CHECK(ign.state() == State::IgnitionOn);
  CHECK(ign.railOn());
  CHECK(!ign.update(true, 5000));                    // no change, no report
  CHECK(!ign.update(false, 6000));
  CHECK(ign.railOn());
  CHECK(ign.update(false, 6000 + DEBOUNCE_MS));
  CHECK(!ign.railOn());
}

static void bouncyKeyDoesNotChatterTheRelay() {
  Ignition ign;
  int changes = 0;
  uint32_t t = 100;
  for (int i = 0; i < 20; i++, t += 5) changes += ign.update(i % 2 == 0, t);  // 5 ms bounces
  CHECK(changes == 0);
  CHECK(!ign.railOn());
  for (int i = 0; i < 10; i++, t += 5) changes += ign.update(true, t);        // then it settles
  CHECK(changes == 1);
  CHECK(ign.railOn());
}

static void keyAlreadyOnAtPowerUp() {
  Ignition ign;
  ign.update(true, 0);
  CHECK(ign.update(true, DEBOUNCE_MS));
  CHECK(ign.railOn());
}

static void survivesMillisWrappingRound() {          // after about 50 days
  Ignition ign;
  const uint32_t nearEnd = 0xFFFFFFFFUL - 9;
  CHECK(!ign.update(true, nearEnd));
  CHECK(!ign.update(true, nearEnd + 15));            // wrapped, only 15 ms later
  CHECK(ign.update(true, nearEnd + DEBOUNCE_MS));
}

static bool type(LineReader &r, const char *s) {
  bool done = false;
  for (; *s; s++) done = r.feed(*s);
  return done;
}

static void readsOneCommandPerLine() {
  LineReader r;
  CHECK(!type(r, "stat"));
  CHECK(type(r, "us\n"));
  CHECK(strcmp(r.line(), "status") == 0);
  CHECK(type(r, "help\r"));                          // CR, LF and CRLF all end a line
  CHECK(strcmp(r.line(), "help") == 0);
  CHECK(!r.feed('\n'));                              // the LF of a CRLF isn't another command
  CHECK(!type(r, "\n\r\n"));                         // blank lines are ignored
  CHECK(type(r, "  version \n"));                    // stray spaces are trimmed
  CHECK(strcmp(r.line(), "version") == 0);
  CHECK(!type(r, "   \n"));
}

static void tooLongALineIsDroppedWhole() {
  LineReader r;
  char big[LINE_MAX_CHARS + 20];
  memset(big, 'x', sizeof big - 1);
  big[sizeof big - 1] = 0;
  CHECK(!type(r, big));
  CHECK(!r.feed('\n'));
  CHECK(type(r, "status\n"));                        // and the next one still works
  CHECK(strcmp(r.line(), "status") == 0);
  big[LINE_MAX_CHARS] = 0;                           // the longest that fits
  CHECK(!type(r, big));
  CHECK(r.feed('\n'));
  CHECK(strlen(r.line()) == LINE_MAX_CHARS);
}

int main() {
  keyTurnsIgnitionOnAndOff();
  bouncyKeyDoesNotChatterTheRelay();
  keyAlreadyOnAtPowerUp();
  survivesMillisWrappingRound();
  readsOneCommandPerLine();
  tooLongALineIsDroppedWhole();
  printf("test_loom.cpp: %d passed, %d failed\n", passed, failed);
  return failed != 0;
}
