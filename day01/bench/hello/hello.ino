// Day 1 – hello: the Mega talks back over USB serial.
//
// On boot it says hello, then prints its uptime every 5 seconds and repeats
// back anything you type, except status, which it answers. From Day 3 this same serial link becomes the loom
// controller's console, so it's worth getting comfortable with it now.
//
// Note: opening the serial monitor resets the Mega, so you'll see the banner
// again each time you connect. That's the board, not a bug.

const unsigned long BAUD = 115200;
const unsigned long UPTIME_EVERY_MS = 5000;
const size_t LINE_MAX = 64;          // longer lines are cut short, never overflowed

char line[LINE_MAX + 1];             // +1 for the terminating '\0'
size_t lineLen = 0;
unsigned long lastUptime = 0;

void setup() {
  Serial.begin(BAUD);
  Serial.println(F("mc-loom-sim day 1: hello from the Mega"));
  Serial.print(F("board: ATmega2560 @ "));
  Serial.print(F_CPU / 1000000UL);
  Serial.println(F(" MHz"));
  Serial.println(F("type something and press Enter, or try status"));
}

void loop() {
  unsigned long now = millis();
  if (now - lastUptime >= UPTIME_EVERY_MS) {
    lastUptime = now;
    Serial.print(F("uptime "));
    Serial.print(now / 1000UL);
    Serial.println(F("s"));
  }

  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r') continue;               // some terminals send \r\n; ignore the \r
    if (c == '\n') {
      line[lineLen] = '\0';
      if (strcmp(line, "status") == 0) {
        Serial.print(F("status: running for "));
        Serial.print(now / 1000UL);
        Serial.println(F("s"));
      } else {
        Serial.print(F("you said: "));
        Serial.println(line);
      }
      lineLen = 0;
    } else if (lineLen < LINE_MAX) {
      line[lineLen++] = c;
    }                                       // else: buffer full, drop the extra characters
  }
}
