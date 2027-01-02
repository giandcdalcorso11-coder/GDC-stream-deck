# Software v2

Sketch Arduino: `orologio_clessidra_v2/` (apri `orologio_clessidra_v2.ino`; `matrici.h` e `matrici2.h` nella stessa cartella, uguali a quelli della v1).

Librerie da installare: **LedControl**, **TM1637** (TM1637Display), **RTClib** (Adafruit).

Novità rispetto alla v1:
- 3 pulsanti (SU, GIÙ, MENU) per impostare l'ora senza modificare e ricaricare lo sketch.
- Se l'RTC ha perso l'alimentazione (`rtc.lostPower()`), l'ora viene impostata all'orario di compilazione.
- Display TM1637 montato capovolto di 180° (funzione `flip180`).
- Luminosità con filtro anti-sfarfallio sul potenziometro, lettura dei pulsanti con anti-rimbalzo, nessun `delay` lungo.
- Rimosso il supporto all'ora legale con `#define`: l'ora si regola dal menu.

Dettagli in `../../funzionamento.md`.

## Prova della logica (senza scheda)

La logica dei pulsanti e del menu dell'ora è stata provata al computer con un simulatore (finti Arduino, display e RTC): all'avvio con RTC a posto non riscrive l'ora; con RTC senza alimentazione imposta l'ora di compilazione; MENU, SU e GIÙ cambiano ore e minuti e salvano a secondi zero; le ore restano in 0-23; un impulso troppo breve viene scartato dall'anti-rimbalzo. Lo sketch è stato poi **provato dall'autore sul dispositivo reale e funziona**: l'orologio è stato consegnato ed è in uso. (Il simulatore al computer non sostituisce quella prova: non usa le librerie reali.)

Suggerimento: ogni giro dello sketch stampa una riga sulla seriale a 9600 baud; la stampa rallenta il programma (circa un giro ogni 50-100 ms). Funziona, ma se un pulsante sembra "perdere" pressioni brevi tieni premuto un po' più a lungo o commenta le righe `Serial.print`.
