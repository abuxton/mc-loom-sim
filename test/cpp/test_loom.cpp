// Host tests for the controller's logic: no Arduino needed. Run with `make test`.
#include <stdio.h>
#include <string.h>

#include "../../firmware/loom/src/button.h"
#include "../../firmware/loom/src/config.h"
#include "../../firmware/loom/src/ignition.h"
#include "../../firmware/loom/src/input_command.h"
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

// Plays a button through time, a millisecond at a time, and collects what it reports.
struct Player {
  Button button;
  uint32_t t;
  char log[80];
  explicit Player(uint32_t start = 1000) : t(start) { log[0] = 0; }
  void play(bool down, uint32_t ms) {
    static const char *const NAMES[] = {"", "down ", "tap ", "press ", "hold ", "double "};
    for (uint32_t i = 0; i < ms; i++, t++) strcat(log, NAMES[static_cast<int>(button.update(down, t))]);
  }
  bool said(const char *expected) {                  // and forget it, ready for the next bit
    bool same = strcmp(log, expected) == 0;
    if (!same) printf("  got '%s', expected '%s'\n", log, expected);
    log[0] = 0;
    return same;
  }
};

static void tellsATapFromAPressFromAHold() {
  struct { uint32_t ms; const char *says; } cases[] = {
    {TAP_MS - 1, "down tap "},   {TAP_MS, "down press "},
    {HOLD_MS - 1, "down press "}, {HOLD_MS, "down hold "}, {5000, "down hold "},
  };
  for (auto &c : cases) {
    Player p;
    p.play(true, c.ms);
    p.play(false, 1000);
    CHECK(p.said(c.says));
  }
}

static void holdIsReportedWhileStillDown() {
  Player p;
  p.play(true, HOLD_MS);
  CHECK(p.said("down "));
  p.play(true, 1);
  CHECK(p.said("hold "));
  CHECK(p.button.isDown());
  p.play(true, 5000);
  p.play(false, 1000);
  CHECK(p.said(""));                                 // once only, and nothing on letting go
  CHECK(!p.button.isDown());
}

static void twoQuickTapsAreADouble() {
  Player p;
  p.play(true, 100); p.play(false, DOUBLE_MS); p.play(true, 100); p.play(false, 1000);
  CHECK(p.said("down tap down double "));
  p.play(true, 100); p.play(false, DOUBLE_MS + 1); p.play(true, 100); p.play(false, 1000);
  CHECK(p.said("down tap down tap "));               // too slow: two taps
  for (int i = 0; i < 3; i++) { p.play(true, 100); p.play(false, 100); }
  CHECK(p.said("down tap down double down tap "));   // a third tap starts again
  p.play(false, 1000);
  p.play(true, 100); p.play(false, 100); p.play(true, 500); p.play(false, 1000);
  CHECK(p.said("down tap down press "));             // the second one has to be a tap too
}

static void bouncyButtonIsOnePress() {
  Player p;
  for (int i = 0; i < 6; i++) { p.play(true, 2); p.play(false, 2); }
  p.play(true, 100);
  for (int i = 0; i < 6; i++) { p.play(false, 2); p.play(true, 2); }
  p.play(false, 1000);
  CHECK(p.said("down tap "));
  p.play(true, DEBOUNCE_MS); p.play(false, 1000);    // a blip shorter than that is nothing
  CHECK(p.said(""));
}

static void buttonSurvivesMillisWrappingRound() {
  Player p(0xFFFFFFFFUL - 50);
  p.play(true, 100); p.play(false, 100); p.play(true, 100); p.play(false, 1000);
  CHECK(p.said("down tap down double "));
}

static bool parses(const char *line, bool down, Input input, uint16_t ms) {
  InputCommand c;
  return parseInputCommand(line, c) && c.down == down && c.input == input && c.ms == ms;
}

static void readsPressAndRelease() {
  InputCommand c;
  CHECK(parses("press left", true, Input::Left, 0));
  CHECK(parses("press left 100", true, Input::Left, 100));
  CHECK(parses("press  aux2  1500", true, Input::Aux2, 1500));
  CHECK(parses("release horn", false, Input::Horn, 0));
  CHECK(parses("press start 60000", true, Input::Start, 60000));
  const char *bad[] = {"press", "press ", "release", "press lefty", "press lef", "press left 0", "press left -5",
                       "press left 1x", "press left 60001", "press left 99999999999", "press left 100 200",
                       "release left 100", "pressleft", "pressed left", "status", ""};
  for (const char *line : bad) {
    bool ok = parseInputCommand(line, c);
    if (ok) printf("  accepted '%s'\n", line);
    CHECK(!ok);
  }
}

static void everyInputHasItsOwnNameAndPin() {
  for (uint8_t i = 0; i < INPUT_COUNT; i++) {
    CHECK(inputName(static_cast<Input>(i))[0] != 0);
    for (uint8_t j = 0; j < i; j++) {
      CHECK(strcmp(inputName(static_cast<Input>(i)), inputName(static_cast<Input>(j))) != 0);
      CHECK(INPUT_PINS[i] != INPUT_PINS[j]);
    }
  }
}

int main() {
  keyTurnsIgnitionOnAndOff();
  bouncyKeyDoesNotChatterTheRelay();
  keyAlreadyOnAtPowerUp();
  survivesMillisWrappingRound();
  tellsATapFromAPressFromAHold();
  holdIsReportedWhileStillDown();
  twoQuickTapsAreADouble();
  bouncyButtonIsOnePress();
  buttonSurvivesMillisWrappingRound();
  readsPressAndRelease();
  everyInputHasItsOwnNameAndPin();
  readsOneCommandPerLine();
  tooLongALineIsDroppedWhole();
  printf("test_loom.cpp: %d passed, %d failed\n", passed, failed);
  return failed != 0;
}
