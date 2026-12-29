// Day 5 – flasher: the same flash done two ways. One of them can't see your thumb.
//
// The green tell-tale on D7 flashes 90 times a minute. Tap the LEFT button and it
// counts what it saw. Type delay or millis to swap between the two ways of doing
// it, and status for the count.

const uint8_t TELL_TALE = 7;         // LED and 220 ohm resistor to earth
const uint8_t LEFT_BUTTON = 23;      // button between D23 and earth
const unsigned long BAUD = 115200;
const unsigned long HALF_FLASH_MS = 333;
const unsigned long DEBOUNCE_MS = 30;

bool useDelay = true;
unsigned int seen = 0;
bool down = false;                   // what we believe about the button
bool lastPin = HIGH;
unsigned long movedAt = 0;

void setup() {
  pinMode(TELL_TALE, OUTPUT);
  pinMode(LEFT_BUTTON, INPUT_PULLUP);
  Serial.begin(BAUD);
  Serial.println(F("mc-loom-sim day 5: tap LEFT ten times, then type status"));
}

void setDown(bool nowDown) {
  if (nowDown && !down) {
    seen++;
    Serial.print(F("left: seen "));
    Serial.println(seen);
  }
  down = nowDown;
}

void flashWithDelay() {
  digitalWrite(TELL_TALE, HIGH);
  delay(HALF_FLASH_MS);              // the whole Mega stops here
  digitalWrite(TELL_TALE, LOW);
  delay(HALF_FLASH_MS);              // and here
  setDown(digitalRead(LEFT_BUTTON) == LOW);   // one look for every whole flash
}

void flashWithMillis() {
  bool lit = (millis() / HALF_FLASH_MS) % 2 == 0;    // which half are we in? Then carry on
  digitalWrite(TELL_TALE, lit ? HIGH : LOW);

  bool pin = digitalRead(LEFT_BUTTON);               // thousands of looks a second
  if (pin != lastPin) {
    lastPin = pin;
    movedAt = millis();
  }
  if (millis() - movedAt >= DEBOUNCE_MS) setDown(pin == LOW);
}

void printStatus() {
  Serial.print(F("using  "));
  Serial.println(useDelay ? F("delay") : F("millis"));
  Serial.print(F("in     LEFT="));
  Serial.println(digitalRead(LEFT_BUTTON) == LOW ? 1 : 0);
  Serial.print(F("seen   "));
  Serial.println(seen);
}

void use(bool d) {
  useDelay = d;
  seen = 0;
  printStatus();
}

// Type a word and press Enter.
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
    else if (strcmp(line, "delay") == 0) use(true);
    else if (strcmp(line, "millis") == 0) use(false);
    else Serial.println(F("type status, delay or millis"));
  }
}

void loop() {
  if (useDelay) flashWithDelay();
  else flashWithMillis();
  readCommands();
}
