// stream friend - Step 1: quattro schermate tipografiche in orizzontale,
// scelte in base all'ora presa via Wi-Fi (NTP).
// Scheda: Waveshare ESP32-C6-LCD-1.47. Libreria: "GFX Library for Arduino" (moononournation).
// Credenziali: copia secrets.example.h in secrets.h (escluso da git).

#include <WiFi.h>
#include <time.h>
#include <ArduinoOTA.h>
#include <Arduino_GFX_Library.h>
#include "secrets.h"
#include "momento.h"

// Aggiornamento via Wi-Fi (OTA): nome e password stanno in secrets.h
#ifndef OTA_HOSTNAME
#define OTA_HOSTNAME "stream-friend"
#endif
#ifndef OTA_PASSWORD
#error "Aggiungi OTA_PASSWORD a secrets.h (vedi secrets.example.h)"
#endif

// Pin della scheda (da schema Waveshare ESP32-C6-LCD-1.47)
#define PIN_MOSI 6
#define PIN_SCLK 7
#define PIN_CS   14
#define PIN_DC   15
#define PIN_RST  21
#define PIN_BL   22
#define PIN_LED  8   // LED RGB WS2812

// Lo schermo ha gli angoli arrotondati: tutto il testo resta dentro questi margini.
// RAGGIO_ANGOLO e' una stima (da misurare sulla scheda e correggere se serve).
#define RAGGIO_ANGOLO 18
#define MARGINE_X     20   // a sinistra e a destra
#define MARGINE_Y     14   // sopra e sotto (orario compreso)

// Fuso orario: Italia (ora legale automatica)
#define TZ_INFO "CET-1CEST,M3.5.0,M10.5.0/3"

Arduino_DataBus *bus = new Arduino_ESP32SPI(PIN_DC, PIN_CS, PIN_SCLK, PIN_MOSI, GFX_NOT_DEFINED);
// Pannello 172x320 con scostamento di 34 pixel; rotazione 1 = orizzontale 320x172
Arduino_GFX *gfx = new Arduino_ST7789(bus, PIN_RST, 1 /*rotazione*/, true /*IPS*/, 172, 320, 34, 0, 34, 0);

int momentoCorrente = -1;
int minutoDisegnato = -1;
bool wifiOk = false;
bool otaAttivo = false;
bool otaInCorso = false;

uint16_t rgb565(uint32_t c) { return gfx->color565((c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF); }

// Testo centrato in orizzontale, con la dimensione piu' grande che entra in maxLarghezza.
void testoCentrato(const char *s, int y, int sizeMax, int sizeMin, int maxLarghezza) {
  int len = strlen(s);
  int size = sizeMax;
  while (size > sizeMin && len * 6 * size > maxLarghezza) size--;
  gfx->setTextSize(size);
  int w = len * 6 * size;
  gfx->setCursor((gfx->width() - w) / 2, y);
  gfx->print(s);
}

void disegnaOra(const Momento &m, const tm &t) {
  char buf[8];
  snprintf(buf, sizeof(buf), "%02d:%02d", t.tm_hour, t.tm_min);
  const int w = 5 * 6 * 2;  // "HH:MM" a dimensione 2 = 60 px
  int x = gfx->width() - MARGINE_X - w;
  gfx->fillRect(x - 4, MARGINE_Y - 2, w + 8, 20, rgb565(m.sfondo));
  gfx->setTextColor(rgb565(m.testo));
  gfx->setTextSize(2);
  gfx->setCursor(x, MARGINE_Y);
  gfx->print(buf);
}

void disegnaMomento(int i, const tm &t) {
  const Momento &m = MOMENTI[i];
  gfx->fillScreen(rgb565(m.sfondo));
  gfx->setTextColor(rgb565(m.testo));
  testoCentrato(m.parola, 52, 8, 3, gfx->width() - 2 * MARGINE_X);
  testoCentrato(m.frase, 128, 3, 1, gfx->width() - 2 * MARGINE_X);
  // LED a bassa luminosita' con il colore del momento
  neopixelWrite(PIN_LED, ((m.led >> 16) & 0xFF) / 8, ((m.led >> 8) & 0xFF) / 8, (m.led & 0xFF) / 8);
  disegnaOra(m, t);
}

void connettiWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
}

// Schermata di avanzamento durante l'aggiornamento OTA
void schermataOta(int percento) {
  gfx->fillScreen(BLACK);
  gfx->setTextColor(WHITE);
  gfx->setTextSize(3);
  gfx->setCursor(30, 40);
  gfx->print("Aggiorno...");
  gfx->drawRect(20, 100, gfx->width() - 40, 24, WHITE);
  gfx->fillRect(22, 102, (gfx->width() - 44) * percento / 100, 20, WHITE);
}

void avviaOta() {
  ArduinoOTA.setHostname(OTA_HOSTNAME);
  ArduinoOTA.setPassword(OTA_PASSWORD);
  ArduinoOTA.onStart([]() { otaInCorso = true; schermataOta(0); });
  ArduinoOTA.onProgress([](unsigned int p, unsigned int tot) {
    static int ultimo = -1;
    int pc = p * 100 / tot;
    if (pc != ultimo) { ultimo = pc; schermataOta(pc); }
  });
  ArduinoOTA.onEnd([]() { gfx->fillScreen(BLACK); });
  ArduinoOTA.onError([](ota_error_t e) {
    otaInCorso = false;
    momentoCorrente = -1;  // ridisegna la schermata normale
    Serial.printf("OTA errore %u\n", e);
  });
  ArduinoOTA.begin();
  otaAttivo = true;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BL, OUTPUT);
  digitalWrite(PIN_BL, HIGH);
  gfx->begin();
  gfx->fillScreen(BLACK);
  gfx->setTextColor(WHITE);
  gfx->setTextSize(2);
  gfx->setCursor(10, 70);
  gfx->print("Connessione...");

  connettiWifi();
  configTzTime(TZ_INFO, "pool.ntp.org", "time.google.com");
}

void loop() {
  static uint32_t ultimoTentativo = 0;
  wifiOk = (WiFi.status() == WL_CONNECTED);
  if (!wifiOk && millis() - ultimoTentativo > 15000) {  // riprova senza bloccare
    ultimoTentativo = millis();
    WiFi.disconnect();
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  }

  // OTA: parte appena c'e' il Wi-Fi; durante l'aggiornamento non si ridisegna nulla
  if (wifiOk && !otaAttivo) avviaOta();
  if (otaAttivo) ArduinoOTA.handle();
  if (otaInCorso) { delay(1); return; }

  tm t;
  // Ora valida solo dopo la prima sincronizzazione NTP (anno >= 2024)
  if (getLocalTime(&t, 10) && t.tm_year >= 124) {
    int i = indiceMomento(t.tm_hour, t.tm_min);
    if (i != momentoCorrente) {
      momentoCorrente = i;
      minutoDisegnato = t.tm_min;
      disegnaMomento(i, t);
    } else if (t.tm_min != minutoDisegnato) {
      minutoDisegnato = t.tm_min;
      disegnaOra(MOMENTI[i], t);
    }
  }
  delay(500);
}
