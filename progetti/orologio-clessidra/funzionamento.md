# Funzionamento

## Come funziona (v1)

- Un **DS3231** tiene l'ora. Il display a 7 segmenti TM1637 mostra `HH:MM`.
- Le due **matrici LED 8×8** formano la clessidra: ogni secondo mostrano un frame (`secondo % 61`, 61 frame per matrice, in `matrici.h` e `matrici2.h`). Nella matrice di sopra la "sabbia" si svuota, in quella di sotto si riempie. Allo scadere del minuto si ricomincia da capo. (Il 61° frame non viene mai mostrato, perché i secondi vanno da 0 a 59.)
- Il **potenziometro** (A0) regola la luminosità: 0-15 per le matrici, 0-7 per il display.
- Ora legale: in cima allo sketch c'è `#define ORA_LEGALE_PLUS1`, commentato di default. Si scommenta d'estate (aggiunge un'ora solo sul display, l'RTC resta sull'ora solare) e si ricarica lo sketch.
- Sulla seriale (9600) lo sketch stampa ora e modalità, circa dieci volte al secondo.

## Il bug della v1

**Sintomo.** Dopo uno stacco di corrente, o ogni volta che l'Arduino si riavvia, l'orologio mostra un'ora sbagliata e per correggerla bisogna modificare il codice e ricaricarlo.

**Causa.** Non è (solo) la pila del modulo RTC. In `setup()` c'è:

```cpp
rtc.adjust(DateTime(2026, 12, 22, 19, 00, 00));
```

Questa riga scrive **a ogni avvio** una data e un'ora fisse nel DS3231. Il DS3231, grazie alla sua pila, avrebbe continuato a contare il tempo anche senza corrente, ma allo riaccensione lo sketch gli sovrascrive l'ora con quella fissa. L'orologio quindi riparte sempre dalle 19:00 del 22/12/2026.

**Soluzione (v2).** Impostare l'ora solo quando il DS3231 l'ha davvero persa (pila scarica o assente), cioè quando `rtc.lostPower()` è vero, e usare come riferimento l'ora di compilazione dello sketch:

```cpp
if (rtc.lostPower()) {
  rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
}
```

Così, con la pila a bottone in buono stato, l'ora sopravvive agli stacchi di corrente e non serve più riflashare. Se la pila si scarica, alla prima riaccensione l'ora ripartirà da quella di compilazione e andrà reimpostata (con questa riga si ricompila e si ricarica lo sketch). Se dopo la correzione l'ora si perde ancora, sostituire la pila CR2032 del modulo.

*(Questa correzione è la soluzione prevista: va confermata sullo sketch v2 e provata sul dispositivo.)*

## v2

Da scrivere: pulsanti, funzioni nuove.
