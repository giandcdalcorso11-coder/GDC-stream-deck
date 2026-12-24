// Logica pura (senza hardware): sceglie il momento della giornata dall'ora.
// Separata dallo sketch per poterla provare sul PC (vedi test_momento.cpp).
#pragma once
#include <stdint.h>

struct Momento {
  const char *etichetta;  // piccola, in alto a sinistra
  const char *parola;     // parola grande
  const char *frase;      // frase in corsivo (UTF-8, accenti ammessi)
  uint32_t sfondo;        // 0xRRGGBB (palette brand book GDC)
  uint32_t testo;
  uint32_t accento;       // le due lineette del marchio
  uint32_t led;
};

// Ogni momento dura fino all'inizio del successivo.
static const Momento MOMENTI[] = {
  {"01 / RISVEGLIO",   "SU, DAI",    "Un punto alla volta.",       0xF5F0E8, 0x1C1713, 0xE8C547, 0xE8C547},  // 07:00 Carta
  {"02 / ALLENAMENTO", "SPINGI",     "Fatica oggi, punto domani.", 0x2B5F8E, 0xF5F0E8, 0xE8C547, 0x2B5F8E},  // 10:30 Blu (Athlete)
  {"03 / SERA",        "BEL LAVORO", "Recuperare è allenarsi.",    0x4A7C59, 0xF5F0E8, 0xE8C547, 0x4A7C59},  // 19:00 Verde taglio (Maker)
  {"04 / NOTTE",       "z z z",      "A domani.",                  0x1C1713, 0xC8A96E, 0x8B7355, 0x201808},  // 23:00 Nero caldo
};

// Minuti dalla mezzanotte in cui inizia ciascun momento.
static const int INIZIO_MIN[] = {7 * 60, 10 * 60 + 30, 19 * 60, 23 * 60};

// Indice del momento per l'ora locale h:m. Dalle 23:00 alle 07:00 e' "Notte".
inline int indiceMomento(int h, int m) {
  int t = h * 60 + m;
  if (t >= INIZIO_MIN[3] || t < INIZIO_MIN[0]) return 3;
  if (t >= INIZIO_MIN[2]) return 2;
  if (t >= INIZIO_MIN[1]) return 1;
  return 0;
}
