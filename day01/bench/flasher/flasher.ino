// Day 1 – flasher: the Mega's onboard "L" LED, flashing at indicator speed.
//
// It's Blink, but timed like a motorcycle indicator rather than a once-a-second
// tick, and it uses millis() instead of delay(). delay() stops the whole board,
// and from Day 3 the Mega has a loom to look after while the indicators flash,
// so we may as well start as we mean to go on.

// 90 flashes a minute: the middle of the UK/UNECE indicator range (60–120). Your indicators on Day 05 will use this.
const unsigned long FLASH_HALF_PERIOD_MS = 333;   // 333 ms on, 333 ms off ≈ 90 flashes/min

unsigned long lastToggle = 0;
bool lampOn = false;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);   // D13 on the Mega, the LED marked "L"
}

void loop() {
  unsigned long now = millis();
  // Subtracting (rather than comparing against a future time) keeps working
  // when millis() wraps round after about 49 days.
  if (now - lastToggle >= FLASH_HALF_PERIOD_MS) {
    lastToggle = now;
    lampOn = !lampOn;
    digitalWrite(LED_BUILTIN, lampOn ? HIGH : LOW);
  }
}
