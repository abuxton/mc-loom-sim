// Host tests for the controller's logic: no Arduino needed. Run with `make test`.
#include <stdio.h>
#include <string.h>

#include "../../firmware/loom/src/button.h"
#include "../../firmware/loom/src/config.h"
#include "../../firmware/loom/src/ignition.h"
#include "../../firmware/loom/src/indicators.h"
#include "../../firmware/loom/src/input_command.h"
#include "../../firmware/loom/src/line_reader.h"
#include "../../firmware/loom/src/set_command.h"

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

// Two real buttons working the indicators, a millisecond at a time, wired up as loom.ino does it.
struct Bike {
  Button left, right;
  Indicators ind;
  uint32_t t;
  uint32_t cancelMs = 20000;
  bool key = true;
  int changes = 0;
  bool wasLit = false;
  int flashes = 0;                   // times the lamps have come on
  explicit Bike(uint32_t start = 1000) : t(start) {}
  void play(bool l, bool r, uint32_t ms) {
    for (uint32_t i = 0; i < ms; i++, t++) {
      Event le = left.update(l, t), re = right.update(r, t);
      if (key) {
        ind.button(Turn::Left, le, t, cancelMs);
        ind.button(Turn::Right, re, t, cancelMs);
      }
      changes += ind.update(left.isDown(), right.isDown(), key, t);
      bool lit = ind.leftLit(t) || ind.rightLit(t);
      flashes += lit && !wasLit;
      wasLit = lit;
    }
  }
  void tapLeft() { play(true, false, 100); play(false, false, 100); }
  void pressLeft() { play(true, false, 500); play(false, false, 100); }
  void holdLeft() { play(true, false, 1200); play(false, false, 100); }
  void bothFor(uint32_t ms) { play(true, true, ms + DEBOUNCE_MS); play(false, false, 200); }
};

static void flashesAtALegalRate() {
  CHECK(60000 / FLASH_MS >= 60 && 60000 / FLASH_MS <= 120);
  Bike b;
  b.holdLeft();
  uint32_t lit = 0;
  for (uint32_t i = 0; i < FLASH_MS * 10; i++) { b.play(false, false, 1); lit += b.ind.leftLit(b.t); }
  CHECK(lit == FLASH_ON_MS * 10);                    // on half the time
  CHECK(!b.ind.rightLit(b.t));
}

static void lampComesOnTheMomentYouPress() {
  Bike b;
  b.play(true, false, DEBOUNCE_MS + 1);
  CHECK(b.ind.turn() == Turn::Left);
  CHECK(b.ind.leftLit(b.t));
}

static void tapIsThreeFlashes() {
  Bike b;
  b.tapLeft();
  b.play(false, false, 10000);
  CHECK(b.ind.turn() == Turn::Off);
  CHECK(b.flashes == 3);
  CHECK(b.changes == 2);                             // on, off
}

static void pressCancelsItselfAndHoldDoesNot() {
  Bike p, h;
  p.pressLeft();
  uint32_t secs = 0;
  CHECK(p.ind.secondsLeft(p.t, secs) && secs == 20);
  p.play(false, false, 19000);
  CHECK(p.ind.turn() == Turn::Left);
  p.play(false, false, 1000);
  CHECK(p.ind.turn() == Turn::Off);
  h.holdLeft();
  CHECK(!h.ind.secondsLeft(h.t, secs));
  h.play(false, false, 120000);
  CHECK(h.ind.turn() == Turn::Left);
}

static void withCancelOffATapStaysOn() {
  Bike b;
  b.cancelMs = 0;
  b.tapLeft();
  b.play(false, false, 120000);
  CHECK(b.ind.turn() == Turn::Left);
}

static void sameSideAgainIsOff() {
  void (Bike::*ways[])() = {&Bike::tapLeft, &Bike::pressLeft, &Bike::holdLeft};
  for (auto way : ways) {
    Bike b;
    b.holdLeft();
    b.play(false, false, 1000);
    (b.*way)();
    CHECK(b.ind.turn() == Turn::Off);                // however long you lean on it
    b.play(false, false, 5000);
    CHECK(b.ind.turn() == Turn::Off);
  }
}

static void aQuickTapAfterSwitchingOffIsStillALaneChange() {
  Bike b;                                            // on, off, on: the button calls the last one a double
  b.holdLeft();
  b.play(false, false, 1000);
  b.tapLeft();
  CHECK(b.ind.turn() == Turn::Off);
  b.tapLeft();
  CHECK(b.ind.turn() == Turn::Left);
  b.play(false, false, 5000);
  CHECK(b.ind.turn() == Turn::Off);
}

static void otherSideSwitchesOver() {
  Bike b;
  b.holdLeft();
  b.play(false, true, 500);
  CHECK(b.ind.turn() == Turn::Right);
  CHECK(!b.ind.leftLit(b.t));
  b.play(false, false, 30000);
  CHECK(b.ind.turn() == Turn::Off);                  // the new side cancels, though the old one wouldn't
}

static void bothForTwoSecondsIsHazards() {
  Bike b;
  b.bothFor(HAZARD_MS - 50);
  CHECK(b.ind.turn() == Turn::Off);                  // not long enough, and nothing left on by accident
  b.bothFor(HAZARD_MS + 50);
  CHECK(b.ind.turn() == Turn::Hazards);
  b.play(false, false, 60000);
  CHECK(b.ind.turn() == Turn::Hazards);              // no auto-cancel
  bool apart = false;
  for (uint32_t i = 0; i < FLASH_MS * 3; i++) { b.play(false, false, 1); apart |= b.ind.leftLit(b.t) != b.ind.rightLit(b.t); }
  CHECK(!apart);
  b.pressLeft();
  CHECK(b.ind.turn() == Turn::Hazards);              // one button on its own does nothing
  b.bothFor(5000);                                   // and it's once a go, not once every two seconds
  CHECK(b.ind.turn() == Turn::Off);
}

static void sloppyThumbsStillGetHazards() {
  Bike b;
  b.play(true, false, 700);                          // left well before right
  b.play(true, true, HAZARD_MS + 100);
  CHECK(b.ind.turn() == Turn::Hazards);
  b.play(false, true, 1500);                         // and let go one at a time
  b.play(false, false, 200);
  CHECK(b.ind.turn() == Turn::Hazards);
  b.play(true, true, 500);
  b.play(false, true, 300);                          // gave up, but right's still down
  b.play(true, true, 1700);                          // left again: the two seconds start again
  CHECK(b.ind.turn() == Turn::Hazards);
}

static void keyOffStopsIndicatorsButNotHazards() {
  Bike b;
  b.holdLeft();
  b.key = false;
  b.play(false, false, 10);
  CHECK(b.ind.turn() == Turn::Off);
  b.pressLeft();
  CHECK(b.ind.turn() == Turn::Off);
  b.bothFor(3000);
  CHECK(b.ind.turn() == Turn::Off);                  // can't start them without the key
  b.key = true;
  b.bothFor(3000);
  b.key = false;
  b.play(false, false, 60000);
  CHECK(b.ind.turn() == Turn::Hazards);
  b.bothFor(3000);
  CHECK(b.ind.turn() == Turn::Off);                  // but you can always stop them
}

static void keyTurnedOnWithAButtonHeldDoesNothing() {
  Bike b;
  b.key = false;
  b.play(true, false, 500);
  b.key = true;
  b.play(true, false, 5000);
  b.play(false, false, 100);
  CHECK(b.ind.turn() == Turn::Off);
}

static void indicatorsSurviveMillisWrappingRound() {
  Bike b(0xFFFFFFFFUL - 1000);
  b.tapLeft();
  b.play(false, false, 10000);
  CHECK(b.flashes == 3 && b.ind.turn() == Turn::Off);
  Bike h(0xFFFFFFFFUL - 1000);
  h.bothFor(2500);
  CHECK(h.ind.turn() == Turn::Hazards);
}

static void readsSetCancel() {
  uint8_t s = 99;
  CHECK(parseSetCancel("set cancel off", s) && s == 0);
  CHECK(parseSetCancel("set cancel 10", s) && s == 10);
  CHECK(parseSetCancel("set cancel 20", s) && s == 20);
  CHECK(parseSetCancel("set  cancel  30", s) && s == 30);
  const char *bad[] = {"set", "set cancel", "set cancel 15", "set cancel 0", "set cancel 100", "set cancel 10 20",
                       "set cancel 1", "set cancels 10", "setcancel 10", "set cancel offf", "get", ""};
  for (const char *line : bad) {
    s = 99;
    bool ok = parseSetCancel(line, s);
    if (ok) printf("  accepted '%s'\n", line);
    CHECK(!ok && s == 99);
  }
  CHECK(!cancelAllowed(255));                        // what a new Mega's EEPROM reads as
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
  flashesAtALegalRate();
  lampComesOnTheMomentYouPress();
  tapIsThreeFlashes();
  pressCancelsItselfAndHoldDoesNot();
  withCancelOffATapStaysOn();
  sameSideAgainIsOff();
  aQuickTapAfterSwitchingOffIsStillALaneChange();
  otherSideSwitchesOver();
  bothForTwoSecondsIsHazards();
  sloppyThumbsStillGetHazards();
  keyOffStopsIndicatorsButNotHazards();
  keyTurnedOnWithAButtonHeldDoesNothing();
  indicatorsSurviveMillisWrappingRound();
  readsSetCancel();
  readsOneCommandPerLine();
  tooLongALineIsDroppedWhole();
  printf("test_loom.cpp: %d passed, %d failed\n", passed, failed);
  return failed != 0;
}
