// Day 4 – bounce: how many times does one press really press?
//
// Uses Day 2's AUX2 button, still on D32. It watches the pin as fast as it can,
// waits for it to settle, then says how many times the contact moved. Type
// status for how many it's seen and the worst one so far.

const uint8_t AUX2_BUTTON = 32;      // button between D32 and earth
const unsigned long BAUD = 115200;
const unsigned long SETTLE_US = 30000;   // 30 ms with no movement: it's finished

bool settled = HIGH;                 // what the pin was before this lot started
bool last = HIGH;
unsigned int moves = 0;
unsigned long firstMove = 0, lastMove = 0;

unsigned int presses = 0;
unsigned int worstMoves = 0;
unsigned long worstUs = 0;

void setup() {
  pinMode(AUX2_BUTTON, INPUT_PULLUP);    // HIGH until the button joins it to earth
  Serial.begin(BAUD);
  Serial.println(F("mc-loom-sim day 4: press the AUX2 button, or type status"));
}

void printStatus() {
  Serial.print(F("in     AUX2="));
  Serial.println(digitalRead(AUX2_BUTTON) == LOW ? 1 : 0);
  Serial.print(F("count  "));
  Serial.println(presses);
  Serial.print(F("worst  moves: "));
  Serial.print(worstMoves);
  Serial.print(F("  over "));
  Serial.print(worstUs);
  Serial.println(F(" microseconds"));
}

// Type status and press Enter. Anything else gets a hint.
void readCommands() {
  static char line[16];
  static uint8_t len = 0;
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      if (len < sizeof(line) - 1) line[len++] = c;
      continue;
    }
    line[len] = '\0';
    len = 0;
    if (strcmp(line, "status") == 0) printStatus();
    else Serial.println(F("type status and press Enter"));
  }
}

void loop() {
  unsigned long now = micros();
  bool pin = digitalRead(AUX2_BUTTON);

  if (pin != last) {
    if (moves == 0) firstMove = now;
    moves++;
    lastMove = now;
    last = pin;
  }

  if (moves > 0 && now - lastMove >= SETTLE_US) {
    if (pin == settled) Serial.print(F("a blip  "));
    else Serial.print(pin == LOW ? F("press   ") : F("let go  "));
    Serial.print(F("moves: "));
    Serial.print(moves);             // a perfect button would say 1 every time
    Serial.print(F("  over "));
    Serial.print(lastMove - firstMove);
    Serial.println(F(" microseconds"));
    if (settled == HIGH && pin == LOW) presses++;
    if (moves > worstMoves || (moves == worstMoves && lastMove - firstMove > worstUs)) {
      worstMoves = moves;
      worstUs = lastMove - firstMove;
    }
    settled = pin;
    moves = 0;
  }

  if (moves == 0) readCommands();    // not while it's bouncing, or we'd miss some
}
