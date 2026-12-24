// Prova sul PC: g++ -o /tmp/tm test_momento.cpp && /tmp/tm
#include <cstdio>
#include "momento.h"
int main() {
  struct { int h, m, atteso; } t[] = {
    {0,0,3},{6,59,3},{7,0,0},{10,29,0},{10,30,1},{18,59,1},{19,0,2},{22,59,2},{23,0,3},{23,59,3}};
  int err = 0;
  for (auto &c : t) {
    int i = indiceMomento(c.h, c.m);
    if (i != c.atteso) { printf("ERRORE %02d:%02d -> %d (atteso %d)\n", c.h, c.m, i, c.atteso); err++; }
  }
  printf(err ? "FALLITO\n" : "OK: tutti i cambi di momento corretti\n");
  return err;
}
