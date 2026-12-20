/*
  Zero Lag - Traffic Signal Controller (Arduino Uno)

  Receives RED / GREEN commands from the Python application over USB serial
  and drives two LEDs. Timing is decided by the Python side (config.py); this
  sketch only applies the requested state.

  PIN ASSIGNMENTS
    D8  -> 220 ohm resistor -> RED LED anode   (cathode -> GND)
    D9  -> 220 ohm resistor -> GREEN LED anode (cathode -> GND)

  SERIAL PROTOCOL (9600 baud, ASCII, one command per line)
    PING   -> PONG
    RED    -> OK RED       (red on, green off)
    GREEN  -> OK GREEN     (green on, red off)
    other  -> ERR UNKNOWN_COMMAND
    On startup the sketch prints READY.

  SAFETY
    - Starts with both LEDs off, then switches to RED.
    - Only one LED can be on at a time (setSignal() enforces this).
    - Watchdog: if no valid command arrives for WATCHDOG_MS, the signal
      returns to RED. This protects the cycle if the PC stops sending.
    - Non-blocking: no delay() calls, so serial input is always read promptly.
*/

#include <string.h>

const uint8_t RED_PIN = 8;
const uint8_t GREEN_PIN = 9;
const unsigned long BAUD = 9600;
const unsigned long WATCHDOG_MS = 20000UL;   // 20 s without a command -> RED
const size_t LINE_MAX = 32;

enum SignalState { SIG_RED, SIG_GREEN };
SignalState currentState = SIG_RED;
unsigned long lastCommandMs = 0;

char lineBuf[LINE_MAX];
size_t lineLen = 0;

// Single point of control: guarantees the two LEDs are never on together.
void setSignal(SignalState s) {
  bool red = (s == SIG_RED);
  bool green = (s == SIG_GREEN);
  digitalWrite(GREEN_PIN, LOW);   // break-before-make: turn both off first
  digitalWrite(RED_PIN, LOW);
  digitalWrite(RED_PIN, red ? HIGH : LOW);
  digitalWrite(GREEN_PIN, green ? HIGH : LOW);
  currentState = s;
}

void handleCommand(const char* cmd) {
  if (strcmp(cmd, "PING") == 0) {
    Serial.println("PONG");
  } else if (strcmp(cmd, "RED") == 0) {
    setSignal(SIG_RED);
    Serial.println("OK RED");
  } else if (strcmp(cmd, "GREEN") == 0) {
    setSignal(SIG_GREEN);
    Serial.println("OK GREEN");
  } else {
    Serial.println("ERR UNKNOWN_COMMAND");
    return;               // invalid commands do not reset the watchdog
  }
  lastCommandMs = millis();
}

// Reads available bytes without blocking. Completes a command on '\n'.
void readSerial() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      lineBuf[lineLen] = '\0';
      if (lineLen > 0) handleCommand(lineBuf);
      lineLen = 0;
    } else if (lineLen < LINE_MAX - 1) {
      lineBuf[lineLen++] = c;
    } else {
      lineLen = 0;        // line too long: discard it
      Serial.println("ERR LINE_TOO_LONG");
    }
  }
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  digitalWrite(RED_PIN, LOW);
  digitalWrite(GREEN_PIN, LOW);
  Serial.begin(BAUD);
  setSignal(SIG_RED);            // safe default state
  lastCommandMs = millis();
  Serial.println("READY");
}

void loop() {
  readSerial();
  if (millis() - lastCommandMs > WATCHDOG_MS && currentState != SIG_RED) {
    setSignal(SIG_RED);          // silent: keeps the reply stream in sync
    lastCommandMs = millis();
  }
}
