# Software v1

Sketch Arduino: `orologio_clessidra_v1/` (apri `orologio_clessidra_v1.ino` con l'Arduino IDE; `matrici.h` e `matrici2.h` devono stare nella stessa cartella).

Librerie da installare (Gestore librerie): **LedControl**, **TM1637** (TM1637Display), **RTClib** (Adafruit).

**Nota sul bug:** a ogni avvio lo sketch scrive nell'RTC una data fissa (`rtc.adjust(DateTime(...))` in `setup()`): è un rimedio, non una correzione, perché la versione con `rtc.lostPower()` non teneva l'ora. La causa probabile è la pila di backup del modulo RTC; la v1 non verrà più indagata. Vedi `../../funzionamento.md`.
