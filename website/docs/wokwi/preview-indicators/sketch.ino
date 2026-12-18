// STYLE SAMPLE ONLY – a cut-down indicator for comparing diagram styles.
// Press LEFT or RIGHT to start the tell-tale flashing; press again to stop.
// Pins as in docs/wiring/pin-map.md: TURN_L D23, TURN_R D24, tell-tale D7.
const int TURN_L = 23, TURN_R = 24, TELLTALE = 7;
const unsigned long FLASH_HALF_PERIOD_MS = 333;   // about 90 flashes a minute

bool on = false, lampOn = false, lastL = HIGH, lastR = HIGH;
unsigned long lastToggle = 0;

void setup() {
  pinMode(TURN_L, INPUT_PULLUP);   // buttons go to GND, so pressed reads LOW
  pinMode(TURN_R, INPUT_PULLUP);
  pinMode(TELLTALE, OUTPUT);
}

void loop() {
  bool l = digitalRead(TURN_L), r = digitalRead(TURN_R);
  if ((lastL == HIGH && l == LOW) || (lastR == HIGH && r == LOW)) on = !on;
  lastL = l; lastR = r;
  unsigned long now = millis();
  if (!on) lampOn = false;
  else if (now - lastToggle >= FLASH_HALF_PERIOD_MS) { lastToggle = now; lampOn = !lampOn; }
  digitalWrite(TELLTALE, lampOn ? HIGH : LOW);
  delay(10);   // crude debounce, fine for a sample
}
