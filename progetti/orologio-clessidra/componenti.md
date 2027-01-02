# Componenti

La colonna "Versione" dice se la riga vale per v1, v2 o entrambe. **I prezzi sono stime indicative** (mercato italiano, online, circa fine 2026) e vanno verificate: l'unico prezzo visto direttamente è quello dei pulsanti.

## Elettronica

| Componente | Quantità | Versione | Note | Costo indicativo |
| --- | --- | --- | --- | --- |
| Arduino Nano Every | 1 | v1, v2 | ATmega4809, micro USB. Nella v2 si innesta sulla PCB | 15-20 € |
| Modulo RTC DS3231 | 1 | v1, v2 | Con pila a bottone di backup. Libreria `RTC_DS3231` | 3-5 € |
| Matrice LED 8×8 con driver MAX7219 | 2 | v1, v2 | Una in alto, una in basso (clessidra). Libreria LedControl | 2-4 € l'una |
| Display a 7 segmenti a 4 cifre TM1637 | 1 | v1, v2 | Mostra l'ora (HH:MM) | 2-3 € |
| Potenziometro con manopola | 1 | v1, v2 | Regola la luminosità di matrici e display (pin A0). Va in un alloggiamento stampato sul lato della base | 1-2 € |
| Cavetti dupont e filo | alcuni | v1, v2 | Per i collegamenti tra moduli | 2-3 € |
| Cavo USB micro e alimentatore USB 5V | 1 | v1, v2 | Alimentazione e programmazione | di recupero |

## Solo v2

| Componente | Quantità | Note | Costo indicativo |
| --- | --- | --- | --- |
| PCB personalizzata (shield per Nano Every) | 1 | File in [hardware/pcb](hardware/pcb/README.md); i produttori vendono in genere almeno 5 pezzi | 5-10 € + spedizione |
| Header femmina 2,54 mm | 4 × 1x15, 2 × 1x10, 2 × 1x04, 1 × 1x02 | Per la PCB | 2-3 € |
| Pulsanti tattili 6×6 mm con stelo 15 mm (SU, GIÙ, MENU) | 3 | Usati: Garosa 6×6×15 mm. Un capo a GND, pull-up interna dell'Arduino | 15,60 € la confezione da 100 (prezzo visto su Amazon); se ne usano 3 |
| Scheda millefori | 1 | Porta i tre pulsanti, avvitata alla base | 1 € |

## Parti meccaniche

| Componente | Quantità | Versione | Note |
| --- | --- | --- | --- |
| Base e copertura stampate in 3D | 1 + 1 | v1 e v2 (modelli diversi) | PLA, circa 300 g di filamento (stima): vedi [Stampa 3D](modelli-3d/stampa.md). Circa 7 € |
| Magneti a disco Ø 3 × 1 mm | 28 | v1, v2 | 14 nella base e 14 nella copertura, nei fori da Ø 3,4 mm e profondi 1,2 mm: chiudono la copertura. Circa 5-8 € |
| Viti piccole autofilettanti | fino a 14 | v2 | Per i moduli sui perni stampati: la v2 ha 14 fori pilota da Ø 2,0 mm (profondi 3,8-5 mm sui perni corti). Di recupero |
| Viti piccole autofilettanti | fino a 19 | v1 | La v1 ha 4 fori da Ø 1,2 mm, 4 da Ø 2,0 mm e 11 da Ø 2,5 mm. Di recupero |

I numeri di magneti e fori sono ricavati dai modelli 3D (28 fori magneti, 14 più 14, uguali in v1 e v2). Le viti reali dipendono dai moduli che usi: usa viti che entrino a pressione nel foro pilota senza forare la parete.

## Costo totale indicativo (v2)

Circa **60-80 €**, includendo la confezione di pulsanti da 100, la PCB e la stampa. Sommando solo ciò che serve davvero (3 pulsanti) si scende di una decina di euro. È una stima: dipende dai negozi e dalle spedizioni.
