#include <LedControl.h>
#include <TM1637Display.h>
#include <Wire.h>
#include "RTClib.h"
#include "matrici.h"
#include "matrici2.h"
#include <avr/pgmspace.h>

#define DIN1 8
#define CLK1 10
#define CS1 9

#define DIN2 4
#define CLK2 6
#define CS2 5

#define TM1637_CLK 2
#define TM1637_DIO 3

#define POT_PIN A0

#define BTN_UP 11
#define BTN_DOWN 7
#define BTN_MENU A1

LedControl lc1 = LedControl(DIN1, CLK1, CS1, 1);
LedControl lc2 = LedControl(DIN2, CLK2, CS2, 1);
TM1637Display display(TM1637_CLK, TM1637_DIO);
RTC_DS3231 rtc;

byte lastMinute = 255;

enum MenuState {
  NORMAL_MODE,
  EDIT_HOURS,
  EDIT_MINUTES
};

MenuState menuState = NORMAL_MODE;
int editHour = 0;
int editMinute = 0;

unsigned long lastBlinkToggle = 0;
bool blinkState = true;

unsigned long lastPotRead = 0;
float smoothPotValue = 0;
int currentMatrixBrightness = 8;
int currentDisplayBrightness = 4;

const unsigned long debounceDelay = 40;

struct Button {
  uint8_t pin;
  bool stableState;
  bool lastReading;
  unsigned long lastDebounceTime;
};

Button btnUp   = {BTN_UP, HIGH, HIGH, 0};
Button btnDown = {BTN_DOWN, HIGH, HIGH, 0};
Button btnMenu = {BTN_MENU, HIGH, HIGH, 0};

bool buttonFell(Button &btn) {
  bool reading = digitalRead(btn.pin);

  if (reading != btn.lastReading) {
    btn.lastDebounceTime = millis();
    btn.lastReading = reading;
  }

  if ((millis() - btn.lastDebounceTime) > debounceDelay) {
    if (reading != btn.stableState) {
      btn.stableState = reading;
      if (btn.stableState == LOW) {
        return true;
      }
    }
  }

  return false;
}

void showFrame(const byte* const frames[], byte frameIndex, LedControl &lc) {
  const byte (*frame)[8] = (const byte (*)[8]) pgm_read_ptr(&(frames[frameIndex]));
  for (byte row = 0; row < 8; row++) {
    for (byte col = 0; col < 8; col++) {
      byte val = pgm_read_byte(&(frame[row][col]));
      lc.setLed(0, row, col, val);
    }
  }
}

void rotateMatrixRight(const byte (*frame)[8], byte out[8][8]) {
  for (byte i = 0; i < 8; i++) {
    for (byte j = 0; j < 8; j++) {
      out[i][j] = pgm_read_byte(&(frame[7 - j][i]));
    }
  }
}

void showRotatedFrame(const byte* const frames[], byte frameIndex, LedControl &lc) {
  const byte (*frame)[8] = (const byte (*)[8]) pgm_read_ptr(&(frames[frameIndex]));
  static byte rotated[8][8];
  rotateMatrixRight(frame, rotated);
  for (byte row = 0; row < 8; row++) {
    for (byte col = 0; col < 8; col++) {
      lc.setLed(0, row, col, rotated[row][col]);
    }
  }
}

void updateBlink() {
  if (millis() - lastBlinkToggle >= 400) {
    lastBlinkToggle = millis();
    blinkState = !blinkState;
  }
}

// Ruota i segmenti del TM1637 di 180°
uint8_t flip180(uint8_t s) {
  uint8_t out = 0;

  if (s & 0b00000001) out |= 0b00001000; // a -> d
  if (s & 0b00000010) out |= 0b00010000; // b -> e
  if (s & 0b00000100) out |= 0b00100000; // c -> f
  if (s & 0b00001000) out |= 0b00000001; // d -> a
  if (s & 0b00010000) out |= 0b00000010; // e -> b
  if (s & 0b00100000) out |= 0b00000100; // f -> c
  if (s & 0b01000000) out |= 0b01000000; // g -> g
  if (s & 0b10000000) out |= 0b10000000; // colon / dp

  return out;
}

void setFlippedSegments(uint8_t d0, uint8_t d1, uint8_t d2, uint8_t d3, bool colonOn) {
  uint8_t data[4];

  if (colonOn) {
    d1 |= 0x80;
  }

  data[0] = flip180(d3);
  data[1] = flip180(d2);
  data[2] = flip180(d1);
  data[3] = flip180(d0);

  display.setSegments(data);
}

void showNormalTime(int hour, int minute) {
  uint8_t d0 = display.encodeDigit(hour / 10);
  uint8_t d1 = display.encodeDigit(hour % 10);
  uint8_t d2 = display.encodeDigit(minute / 10);
  uint8_t d3 = display.encodeDigit(minute % 10);

  setFlippedSegments(d0, d1, d2, d3, true);
}

void showEditTime() {
  uint8_t d0 = display.encodeDigit(editHour / 10);
  uint8_t d1 = display.encodeDigit(editHour % 10);
  uint8_t d2 = display.encodeDigit(editMinute / 10);
  uint8_t d3 = display.encodeDigit(editMinute % 10);

  if (menuState == EDIT_HOURS && !blinkState) {
    d0 = 0x00;
    d1 = 0x00;
  }

  if (menuState == EDIT_MINUTES && !blinkState) {
    d2 = 0x00;
    d3 = 0x00;
  }

  setFlippedSegments(d0, d1, d2, d3, true);
}

void enterEditMode() {
  DateTime now = rtc.now();
  editHour = now.hour();
  editMinute = now.minute();
  menuState = EDIT_HOURS;
  blinkState = true;
  lastBlinkToggle = millis();
}

void saveEditedTime() {
  DateTime now = rtc.now();
  rtc.adjust(DateTime(now.year(), now.month(), now.day(), editHour, editMinute, 0));
  menuState = NORMAL_MODE;
  lastMinute = 255;
}

void handleButtons() {
  bool upPressed = buttonFell(btnUp);
  bool downPressed = buttonFell(btnDown);
  bool menuPressed = buttonFell(btnMenu);

  if (menuPressed) {
    if (menuState == NORMAL_MODE) {
      enterEditMode();
    } else if (menuState == EDIT_HOURS) {
      menuState = EDIT_MINUTES;
      blinkState = true;
      lastBlinkToggle = millis();
    } else if (menuState == EDIT_MINUTES) {
      saveEditedTime();
    }
  }

  if (menuState == EDIT_HOURS) {
    if (upPressed) {
      editHour = (editHour + 1) % 24;
    }
    if (downPressed) {
      editHour = (editHour + 23) % 24;
    }
  }

  if (menuState == EDIT_MINUTES) {
    if (upPressed) {
      editMinute = (editMinute + 1) % 60;
    }
    if (downPressed) {
      editMinute = (editMinute + 59) % 60;
    }
  }
}

void updateBrightness() {
  if (millis() - lastPotRead < 40) return;
  lastPotRead = millis();

  int raw = analogRead(POT_PIN);
  smoothPotValue = 0.15 * raw + 0.85 * smoothPotValue;

  int newMatrixBrightness = map((int)smoothPotValue, 0, 1023, 0, 15);
  int newDisplayBrightness = map((int)smoothPotValue, 0, 1023, 0, 7);

  if (abs(newMatrixBrightness - currentMatrixBrightness) >= 1) {
    currentMatrixBrightness = newMatrixBrightness;
    lc1.setIntensity(0, currentMatrixBrightness);
    lc2.setIntensity(0, currentMatrixBrightness);
  }

  if (abs(newDisplayBrightness - currentDisplayBrightness) >= 1) {
    currentDisplayBrightness = newDisplayBrightness;
    display.setBrightness(currentDisplayBrightness, true);
  }
}

void setup() {
  Serial.begin(9600);
  Wire.begin();

  pinMode(BTN_UP, INPUT_PULLUP);
  pinMode(BTN_DOWN, INPUT_PULLUP);
  pinMode(BTN_MENU, INPUT_PULLUP);
  pinMode(POT_PIN, INPUT);

  delay(200);

  btnUp.stableState = digitalRead(BTN_UP);
  btnUp.lastReading = btnUp.stableState;
  btnDown.stableState = digitalRead(BTN_DOWN);
  btnDown.lastReading = btnDown.stableState;
  btnMenu.stableState = digitalRead(BTN_MENU);
  btnMenu.lastReading = btnMenu.stableState;

  if (!rtc.begin()) {
    Serial.println("RTC non trovato");
    while (1);
  }

  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }

  lc1.shutdown(0, false);
  lc2.shutdown(0, false);
  lc1.clearDisplay(0);
  lc2.clearDisplay(0);

  int initialPot = analogRead(POT_PIN);
  smoothPotValue = initialPot;
  currentMatrixBrightness = map(initialPot, 0, 1023, 0, 15);
  currentDisplayBrightness = map(initialPot, 0, 1023, 0, 7);

  lc1.setIntensity(0, currentMatrixBrightness);
  lc2.setIntensity(0, currentMatrixBrightness);
  display.setBrightness(currentDisplayBrightness, true);

  menuState = NORMAL_MODE;
  blinkState = true;

  showFrame(frames1, 0, lc1);
  showRotatedFrame(frames2, 0, lc2);
}

void loop() {
  handleButtons();
  updateBrightness();

  DateTime now = rtc.now();
  int hour = now.hour();
  int minute = now.minute();
  byte frameIndex = now.second();

  showFrame(frames1, frameIndex, lc1);
  showRotatedFrame(frames2, frameIndex, lc2);

  if (minute != lastMinute) {
    lastMinute = minute;
    showFrame(frames1, 0, lc1);
    showRotatedFrame(frames2, 0, lc2);
  }

  if (menuState == NORMAL_MODE) {
    showNormalTime(hour, minute);
  } else {
    updateBlink();
    showEditTime();
  }

  Serial.print("RTC: ");
  Serial.print(hour);
  Serial.print(":");
  Serial.print(minute);
  Serial.print(":");
  Serial.print(frameIndex);
  Serial.print("  MENU_STATE=");
  Serial.print(menuState);
  Serial.print("  UP=");
  Serial.print(digitalRead(BTN_UP));
  Serial.print("  DOWN=");
  Serial.print(digitalRead(BTN_DOWN));
  Serial.print("  MENU=");
  Serial.println(digitalRead(BTN_MENU));

  delay(10);
}