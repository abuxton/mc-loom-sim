// Day 3 – relay_click: relay 1 on for two seconds, off for two, for ever.
//
// It proves the relay board's wiring before the key gets involved. Relay 1 is
// the ignition relay for the rest of the build.

const uint8_t IGN_RELAY = 40;        // D40 -> IN1 on the relay board
const unsigned long HOLD_MS = 2000;
const unsigned long BAUD = 115200;

bool relayOn = false;
unsigned long lastChange = 0;

void setup() {
  // The board's inputs are active LOW: LOW is on. So go HIGH before becoming an
  // output, or the relay clicks on at every power-up.
  digitalWrite(IGN_RELAY, HIGH);
  pinMode(IGN_RELAY, OUTPUT);
  Serial.begin(BAUD);
  Serial.println(F("mc-loom-sim day 3: listen for relay 1, or type status"));
}

void printStatus() {
  Serial.print(F("out    IGN="));
  Serial.println(relayOn ? 1 : 0);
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
  unsigned long now = millis();
  if (now - lastChange >= HOLD_MS) {
    lastChange = now;
    relayOn = !relayOn;
    digitalWrite(IGN_RELAY, relayOn ? LOW : HIGH);
    Serial.println(relayOn ? F("relay on  (pin LOW)") : F("relay off (pin HIGH)"));
  }

  readCommands();
}
