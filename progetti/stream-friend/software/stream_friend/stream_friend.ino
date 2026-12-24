// stream friend - Step 1: quattro schermate tipografiche in orizzontale (stile brand book GDC),
// scelte in base all'ora presa via Wi-Fi (NTP). Aggiornamento via Wi-Fi (OTA).
// Scheda: Waveshare ESP32-C6-LCD-1.47. Libreria: "GFX Library for Arduino" (moononournation).
// Credenziali: copia secrets.example.h in secrets.h (escluso da git).
// Font e logo sono generati da strumenti/genera_font.py e strumenti/genera_logo.js.

#include <WiFi.h>
#include <time.h>
#include <ArduinoOTA.h>
#include <Arduino_GFX_Library.h>
#include "secrets.h"
#include "momento.h"
#include "fontparola56.h"
#include "fontparola50.h"
#include "fontparola44.h"
#include "fontparola40.h"
#include "fontparola34.h"
#include "fontfrase24.h"
#include "fontfrase19.h"
#include "fontpiccolo14.h"
#include "logo.h"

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
#define MARGINE_Y     14   // sopra e sotto

// Colori del brand book GDC (Nero caldo e Carta)
#define COL_NERO  0x1C1713
#define COL_CARTA 0xF5F0E8
#define COL_SABBIA 0xC8A96E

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

// Miscela due colori: peso 0..255 del primo (per le etichette meno marcate)
uint32_t miscela(uint32_t a, uint32_t b, int peso) {
  uint32_t out = 0;
  for (int sh = 16; sh >= 0; sh -= 8) {
    int ca = (a >> sh) & 0xFF, cb = (b >> sh) & 0xFF;
    out |= (uint32_t)((ca * peso + cb * (255 - peso)) / 255) << sh;
  }
  return out;
}

// I font hanno i caratteri Latin-1: converte gli accenti UTF-8 (2 byte) in 1 byte.
String latin1(const char *s) {
  String out;
  for (; *s; s++) {
    uint8_t c = *s;
    if ((c == 0xC2 || c == 0xC3) && s[1]) { out += (char)(((c & 0x03) << 6) | (s[1] & 0x3F)); s++; }
    else out += (char)c;
  }
  return out;
}

int larghezza(const String &s) {
  int16_t x, y; uint16_t w, h;
  gfx->getTextBounds(s.c_str(), 0, 0, &x, &y, &w, &h);
  return w + x;  // dall'origine fino al bordo destro dell'ultimo carattere
}

// Testo centrato sulla linea di base y, con il primo font della lista che entra in maxL.
void centrato(const char *utf8, int y, const GFXfont *const *fonts, int n, int maxL) {
  String s = latin1(utf8);
  for (int i = 0; i < n; i++) {
    gfx->setFont(fonts[i]);
    if (larghezza(s) <= maxL || i == n - 1) break;
  }
  int16_t x1, y1; uint16_t w, h;
  gfx->getTextBounds(s.c_str(), 0, y, &x1, &y1, &w, &h);
  gfx->setCursor((gfx->width() - (int)w) / 2 - x1, y);
  gfx->print(s);
}

// Etichetta con spaziatura larga (font piccolo)
void etichetta(const char *s, int x, int y) {
  gfx->setFont(&FontPiccolo14);
  for (; *s; s++) {
    gfx->setCursor(x, y);
    gfx->print(*s);
    x += FontPiccolo14.glyph[(uint8_t)*s - FontPiccolo14.first].xAdvance + 2;  // spaziatura larga
  }
}

void disegnaOra(const Momento &m, const tm &t) {
  char buf[8];
  snprintf(buf, sizeof(buf), "%02d:%02d", t.tm_hour, t.tm_min);
  gfx->setFont(&FontPiccolo14);
  int16_t x1, y1; uint16_t w, h;
  gfx->getTextBounds(buf, 0, 0, &x1, &y1, &w, &h);
  const int baseline = MARGINE_Y + 16;
  gfx->fillRect(gfx->width() - MARGINE_X - 70, MARGINE_Y - 2, 70 + 2, 24, rgb565(m.sfondo));
  gfx->setTextColor(rgb565(m.testo));
  gfx->setCursor(gfx->width() - MARGINE_X - (int)w - x1, baseline);
  gfx->print(buf);
}

void disegnaMomento(int i, const tm &t) {
  const Momento &m = MOMENTI[i];
  gfx->fillScreen(rgb565(m.sfondo));

  gfx->setTextColor(rgb565(miscela(m.testo, m.sfondo, 190)));
  etichetta(m.etichetta, MARGINE_X, MARGINE_Y + 16);

  gfx->setTextColor(rgb565(m.testo));
  static const GFXfont *const parole[] = {&FontParola56, &FontParola50, &FontParola44, &FontParola40, &FontParola34};
  centrato(m.parola, 98, parole, 5, gfx->width() - 2 * MARGINE_X);
  static const GFXfont *const frasi[] = {&FontFrase24, &FontFrase19};
  centrato(m.frase, 132, frasi, 2, gfx->width() - 2 * MARGINE_X);

  // le due lineette del marchio
  gfx->fillRect(gfx->width() / 2 - 34, 147, 28, 4, rgb565(m.accento));
  gfx->fillRect(gfx->width() / 2 + 6, 147, 28, 4, rgb565(m.accento));

  // LED a bassa luminosita' con il colore del momento
  neopixelWrite(PIN_LED, ((m.led >> 16) & 0xFF) / 8, ((m.led >> 8) & 0xFF) / 8, (m.led & 0xFF) / 8);
  disegnaOra(m, t);
}

// Schermata di avvio: logo GDC STUFF (Carta su Nero caldo)
void schermataAvvio() {
  gfx->fillScreen(rgb565(COL_NERO));
  gfx->drawBitmap((gfx->width() - LOGO_W) / 2, (gfx->height() - LOGO_H) / 2, LOGO_BITMAP,
                  LOGO_W, LOGO_H, rgb565(COL_CARTA), rgb565(COL_NERO));
}

// Schermata di avanzamento durante l'aggiornamento OTA
void schermataOta(int percento) {
  gfx->fillScreen(rgb565(COL_NERO));
  gfx->setTextColor(rgb565(COL_CARTA));
  gfx->setFont(&FontFrase24);
  gfx->setCursor(MARGINE_X + 10, 80);
  gfx->print("Aggiorno...");
  const int x = MARGINE_X + 10, w = gfx->width() - 2 * (MARGINE_X + 10);
  gfx->drawRect(x, 100, w, 14, rgb565(COL_SABBIA));
  gfx->fillRect(x + 2, 102, (w - 4) * percento / 100, 10, rgb565(COL_SABBIA));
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
  schermataAvvio();

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  configTzTime(TZ_INFO, "pool.ntp.org", "time.google.com");
  delay(2000);  // il logo resta visibile mentre la scheda si collega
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
