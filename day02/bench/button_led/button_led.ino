// Day 2 – button_led: hold the AUX2 button, the AUX2 lamp lights.
//
// It proves today's wiring: the breakout, the earth rail, and the wire joining
// the bench's earth to the Mega's. Both parts stay where they are for the rest
// of the build. AUX2 is the spare circuit, our "heated grips".

const uint8_t AUX2_BUTTON = 32;      // button between D32 and earth
const uint8_t AUX2_LAMP = 6;         // D6 -> LED -> 220 ohm -> earth
const unsigned long BAUD = 115200;

bool wasPressed = false;
unsigned int presses = 0;

void setup() {
  // The pull-up holds the pin HIGH until the button joins it to earth, so
  // pressed reads LOW. The mo.unit's button inputs switch to earth too.
  pinMode(AUX2_BUTTON, INPUT_PULLUP);
  pinMode(AUX2_LAMP, OUTPUT);
  Serial.begin(BAUD);
  Serial.println(F("mc-loom-sim day 2: hold the AUX2 button"));
}

void loop() {
  bool pressed = digitalRead(AUX2_BUTTON) == LOW;
  digitalWrite(AUX2_LAMP, pressed ? HIGH : LOW);

  if (pressed && !wasPressed) {
    presses++;
    Serial.print(F("press "));
    Serial.println(presses);         // jumps by more than one? That's bounce: Day 4
  }
  wasPressed = pressed;
}
