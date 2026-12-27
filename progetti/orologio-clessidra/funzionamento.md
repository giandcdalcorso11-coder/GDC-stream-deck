# Funzionamento

## Come funziona (v1)

- Un **DS3231** tiene l'ora. Il display a 7 segmenti TM1637 mostra `HH:MM`.
- Le due **matrici LED 8×8** formano la clessidra: ogni secondo mostrano un frame (`secondo % 61`, 61 frame per matrice, in `matrici.h` e `matrici2.h`). Nella matrice di sopra la "sabbia" si svuota, in quella di sotto si riempie. Allo scadere del minuto si ricomincia da capo. (Il 61° frame non viene mai mostrato, perché i secondi vanno da 0 a 59.)
- Il **potenziometro** (A0) regola la luminosità: 0-15 per le matrici, 0-7 per il display.
- Ora legale: in cima allo sketch c'è `#define ORA_LEGALE_PLUS1`, commentato di default. Si scommenta d'estate (aggiunge un'ora solo sul display, l'RTC resta sull'ora solare) e si ricarica lo sketch.
- Sulla seriale (9600) lo sketch stampa ora e modalità, circa dieci volte al secondo.

## Il bug della v1

**Sintomo.** Dopo uno stacco di corrente l'orologio non ritrova da solo l'ora giusta: per correggerla bisogna modificare nel codice la data fissa e ricaricare lo sketch.

**Come è stato aggirato nella v1.** In `setup()` lo sketch scrive nell'RTC una data fissa a ogni avvio:

```cpp
rtc.adjust(DateTime(2026, 12, 22, 19, 00, 00));
```

Non è una correzione: è un rimedio. Ogni riavvio riparte da quella data, quindi dopo uno stacco si cambia la data nel codice e si riflasha.

**Cosa è già stato provato.** Una versione precedente usava il metodo standard, cioè impostare l'ora solo quando l'RTC l'ha persa:

```cpp
if (rtc.lostPower()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
```

Non ha funzionato: l'ora veniva persa comunque. Questo indica che il problema **non è nel software**: il DS3231 non conserva l'ora quando manca l'alimentazione, cioè la sua alimentazione di backup non regge. (Nota: con questa riga, dopo una perdita l'ora riparte da quella di compilazione, che è vecchia, quindi andava comunque reimpostata.)

**Causa probabile (da verificare).** Il backup del DS3231 dipende dalla pila a bottone del modulo (nelle foto si vede una pila a bottone sul modulo RTC). Controlli da fare:
1. Misurare la tensione della pila con un tester: una CR2032 buona è circa 3 V, sotto 2,5 V è da cambiare.
2. Verificare che la pila sia ben a contatto nel supporto.
3. Molti moduli DS3231 economici hanno un circuito di ricarica pensato per pile ricaricabili (LIR2032): con una CR2032 normale, non ricaricabile, la pila si scarica o si rovina in fretta. Soluzioni: usare una LIR2032, oppure togliere il diodo/la resistenza di ricarica del modulo.
4. Alcuni moduli sono cloni con un DS3231 non originale o poco affidabile.

*Stato: la v1 non verrà più modificata né provata su questo punto. Il problema resta noto e aperto nella v1; per costruire si consiglia la v2.*

## v2

Funziona come la v1 (clessidra con le due matrici, ora sul display, potenziometro per la luminosità) e aggiunge tre pulsanti per **impostare l'ora senza ricaricare lo sketch**: questa è la soluzione al bug della v1.

| Pulsante | Funzione |
| --- | --- |
| MENU | Entra nell'impostazione ora; poi passa da ore a minuti; all'ultima pressione salva |
| SU | Aumenta il valore (ore o minuti) |
| GIÙ | Diminuisce il valore |

Come si imposta l'ora:
1. Premi **MENU**: le cifre delle **ore** lampeggiano.
2. Con **SU** e **GIÙ** scegli l'ora (si torna a 0 dopo 23).
3. Premi **MENU**: ora lampeggiano i **minuti**; scegli con SU e GIÙ.
4. Premi **MENU** ancora: l'ora è salvata (secondi a zero) e l'orologio torna normale.

Altre differenze dello sketch:
- Se l'RTC ha perso l'alimentazione, all'avvio imposta l'ora di compilazione (`rtc.lostPower()`); poi si corregge con i pulsanti.
- La data non viene più scritta a ogni avvio: l'ora resta quella dell'RTC. Dopo l'impostazione l'ora si mantiene corretta; i pulsanti servono per correggerla se col tempo deriva o dopo una perdita di alimentazione.
- Il display è capovolto di 180°; le matrici mostrano un frame al secondo (0-59).
- Niente `#define` dell'ora legale: l'ora si regola dal menu.
- La luminosità è filtrata per evitare sfarfallii.
