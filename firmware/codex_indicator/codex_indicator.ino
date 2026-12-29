#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <math.h>
#include "indicator_state.h"

constexpr int SDA_PIN = 4, SCL_PIN = 5;
constexpr int GREEN_PIN = 6, YELLOW_PIN = 7, RED_PIN = 10, BUZZER_PIN = 3;
// Set false for a buzzer driven by the NPN circuit in README.md.
constexpr bool BUZZER_ACTIVE_LOW = true;
constexpr int BUZZER_ON = BUZZER_ACTIVE_LOW ? LOW : HIGH;
constexpr int BUZZER_OFF = BUZZER_ACTIVE_LOW ? HIGH : LOW;
constexpr uint32_t BEEP_PERIOD_MS = 500;
constexpr uint32_t BEEP_ON_MS = 250;
constexpr uint32_t BEEP_COUNT = 3;
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
bool oledReady = false;

State state = State::Idle;
uint32_t stateSince = 0, lastFrame = 0;
bool buzzing = false;
char line[32];
size_t lineLength = 0;
bool overflow = false;

const char* stateName(State s) {
  switch (s) {
    case State::Idle: return "IDLE";
    case State::Running: return "RUNNING";
    case State::Approval: return "APPROVAL";
    case State::Done: return "DONE";
    case State::Error: return "ERROR";
  }
  return "IDLE";
}

void setState(State next) {
  if (next == state) return;
  state = next;
  stateSince = millis();
  buzzing = next == State::Done;
  digitalWrite(BUZZER_PIN, buzzing ? BUZZER_ON : BUZZER_OFF);
}

void receiveCommands() {
  while (Serial.available()) {
    char c = static_cast<char>(Serial.read());
    if (c == '\r') continue;
    if (c == '\n') {
      if (!overflow) {
        line[lineLength] = '\0';
        if (!strcmp(line, "IDLE")) setState(State::Idle);
        else if (!strcmp(line, "RUNNING")) setState(State::Running);
        else if (!strcmp(line, "APPROVAL")) setState(State::Approval);
        else if (!strcmp(line, "DONE")) setState(State::Done);
        else if (!strcmp(line, "ERROR")) setState(State::Error);
      }
      lineLength = 0;
      overflow = false;
    } else if (lineLength < sizeof(line) - 1 && !overflow) {
      line[lineLength++] = c;
    } else {
      overflow = true;
    }
  }
}

void updateOutputs(uint32_t now) {
  uint32_t elapsed = now - stateSince;
  int green = 0, yellow = 0, red = 0;
  switch (state) {
    case State::Idle: {
      float wave = (1.0f - cosf(2.0f * PI * (elapsed % 2400) / 2400.0f)) * 0.5f;
      green = 8 + static_cast<int>(wave * 247);
      break;
    }
    case State::Running: yellow = (elapsed % 1000 < 500) ? 255 : 0; break;
    case State::Approval: yellow = (elapsed % 500 < 250) ? 255 : 0; break;
    case State::Done: green = 255; break;
    case State::Error: red = 255; break;
  }
  analogWrite(GREEN_PIN, green);
  analogWrite(YELLOW_PIN, yellow);
  analogWrite(RED_PIN, red);
  if (buzzing) {
    if (elapsed >= BEEP_PERIOD_MS * BEEP_COUNT) {
      buzzing = false;
      digitalWrite(BUZZER_PIN, BUZZER_OFF);
    } else {
      bool pulseOn = elapsed % BEEP_PERIOD_MS < BEEP_ON_MS;
      digitalWrite(BUZZER_PIN, pulseOn ? BUZZER_ON : BUZZER_OFF);
    }
  }
}

void drawIcon(uint32_t elapsed) {
  const uint16_t w = SSD1306_WHITE;
  if (state == State::Idle) {
    int r = 7 + (elapsed / 150) % 5;
    oled.drawCircle(64, 32, r, w);
    oled.fillCircle(64, 32, 3, w);
  } else if (state == State::Running) {
    int active = (elapsed / 120) % 8;
    for (int i = 0; i < 8; ++i) {
      float a = i * PI / 4;
      int x = 64 + roundf(10 * cosf(a)), y = 32 + roundf(10 * sinf(a));
      if (i == active) oled.fillCircle(x, y, 3, w);
      else oled.drawCircle(x, y, 1, w);
    }
  } else if (state == State::Approval) {
    oled.setTextSize(3);
    oled.setCursor(55, 21);
    oled.print('?');
  } else if (state == State::Done) {
    oled.drawLine(52, 32, 61, 40, w);
    oled.drawLine(61, 40, 77, 23, w);
    oled.drawLine(52, 33, 61, 41, w);
    oled.drawLine(61, 41, 77, 24, w);
  } else {
    oled.drawTriangle(64, 19, 51, 43, 77, 43, w);
    oled.drawFastVLine(64, 26, 9, w);
    oled.fillCircle(64, 39, 1, w);
  }
}

void drawScreen(uint32_t now) {
  if (!oledReady || now - lastFrame < 80) return;
  lastFrame = now;
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  oled.print("CODEX STATUS");
  oled.drawFastHLine(0, 10, 128, SSD1306_WHITE);
  drawIcon(now - stateSince);
  oled.setTextSize(2);
  const char* label = stateName(state);
  oled.setCursor((128 - static_cast<int>(strlen(label)) * 12) / 2, 48);
  oled.print(label);
  oled.display();
}

bool i2cPresent(uint8_t address) {
  Wire.beginTransmission(address);
  return Wire.endTransmission() == 0;
}

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, BUZZER_OFF);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(YELLOW_PIN, OUTPUT);
  pinMode(RED_PIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  uint8_t address = i2cPresent(0x3C) ? 0x3C : (i2cPresent(0x3D) ? 0x3D : 0);
  if (address) oledReady = oled.begin(SSD1306_SWITCHCAPVCC, address, true, false);
  stateSince = millis();
}

void loop() {
  receiveCommands();
  uint32_t now = millis();
  updateOutputs(now);
  drawScreen(now);
  delay(5);
}
