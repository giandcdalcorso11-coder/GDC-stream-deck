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
#define POT_PIN A0
#define TM1637_CLK 2
#define TM1637_DIO 3

LedControl lc1 = LedControl(DIN1, CLK1, CS1, 1);
LedControl lc2 = LedControl(DIN2, CLK2, CS2, 1);
TM1637Display display(TM1637_CLK, TM1637_DIO);
RTC_DS3231 rtc;

byte lastMinute = 255;

// === CAMBIA SOLO QUI ===
// Per ORA LEGALE (solo estate): scommenta
// #define ORA_LEGALE_PLUS1

void showFrame(const byte* const frames[], byte frameIndex, LedControl &lc) {
  const byte (*frame)[8];
  frame = (const byte (*)[8]) pgm_read_ptr(&(frames[frameIndex]));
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
  const byte (*frame)[8];
  frame = (const byte (*)[8]) pgm_read_ptr(&(frames[frameIndex]));
  static byte rotated[8][8];
  rotateMatrixRight(frame, rotated);
  for (byte row = 0; row < 8; row++) {
    for (byte col = 0; col < 8; col++) {
      lc.setLed(0, row, col, rotated[row][col]);
    }
  }
}

int mapBrightnessMatrix(int potValue) {
  return map(potValue, 0, 1023, 0, 15);
}

int mapBrightnessDisplay(int potValue) {
  return map(potValue, 0, 1023, 0, 7);
}

void setup() {
  Serial.begin(9600);
  if (!rtc.begin()) {
    Serial.println("RTC non trovato");
    while (1);
  }
  rtc.adjust(DateTime(2026, 12, 22, 19, 00, 00));

  lc1.shutdown(0, false); lc1.setIntensity(0, 8); lc1.clearDisplay(0);
  lc2.shutdown(0, false); lc2.setIntensity(0, 8); lc2.clearDisplay(0);
  display.setBrightness(0x0f);
  pinMode(POT_PIN, INPUT);
  showFrame(frames1, 0, lc1);
  showRotatedFrame(frames2, 0, lc2);
}

void loop() {
  DateTime now = rtc.now();
  
  int hour = now.hour();
  
  #ifdef ORA_LEGALE_PLUS1
    hour += 1;
    if (hour >= 24) hour -= 24;
  #endif

  byte frameIndex = now.second() % 61;
  showFrame(frames1, frameIndex, lc1);
  showRotatedFrame(frames2, frameIndex, lc2);

  if (now.minute() != lastMinute) {
    lastMinute = now.minute();
    showFrame(frames1, 0, lc1);
    showRotatedFrame(frames2, 0, lc2);
  }

  int potValue = analogRead(POT_PIN);
  int brightness = mapBrightnessMatrix(potValue);
  lc1.setIntensity(0, brightness);
  lc2.setIntensity(0, brightness);
  display.setBrightness(mapBrightnessDisplay(potValue));

  int displayTime = hour * 100 + now.minute();
  display.showNumberDecEx(displayTime, 0b01000000, true);

  Serial.print("RTC: ");
  Serial.print(now.hour());
  Serial.print(":");
  Serial.print(now.minute());
  Serial.print(" | Display: ");
  Serial.print(hour);
  Serial.print(":");
  Serial.println(now.minute());
  Serial.print("Modalità: ");
  #ifdef ORA_LEGALE_PLUS1
    Serial.println("LEGALE (+1)");
  #else
    Serial.println("SOLARE (0)");
  #endif

  delay(100);
}
