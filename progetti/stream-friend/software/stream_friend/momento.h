// Logica pura (senza hardware): sceglie il momento della giornata dall'ora.
// Separata dallo sketch per poterla provare sul PC (vedi test_momento.cpp).
#pragma once
#include <stdint.h>

struct Momento {
  const char *nome;
  const char *parola;   // parola grande
  const char *frase;
  uint32_t sfondo;      // 0xRRGGBB
  uint32_t testo;
  uint32_t led;
};

// Ogni momento dura fino all'inizio del successivo.
static const Momento MOMENTI[] = {
  {"Risveglio",   "SU, DAI",    "Un punto alla volta.",       0xFFE6C7, 0x2A1C10, 0xFFB14A},  // 07:00
  {"Allenamento", "SPINGI",     "Fatica oggi, punto domani.", 0xB8321C, 0xFFFFFF, 0xFF3B1F},  // 10:30
  {"Sera",        "BEL LAVORO", "Recuperare e' allenarsi.",   0x2E2350, 0xFFE9C2, 0xC77D2E},  // 19:00
  {"Notte",       "z z z",      "A domani.",                  0x07090F, 0x8C96B3, 0x161B30},  // 23:00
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
