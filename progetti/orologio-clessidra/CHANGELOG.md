# Changelog

## v2
- Risolto il problema dell'ora della v1: l'ora si imposta dal menu con i pulsanti, senza riflashare; lo sketch non riscrive più l'ora a ogni avvio.
- Aggiunti 3 pulsanti (SU, GIÙ, MENU) su una scheda millefori avvitata alla base.
- PCB personalizzata (shield per Arduino Nano Every) con header comodi e 5V/GND moltiplicati, al posto dei fili saldati.
- Nuovi modelli 3D (base e copertura).
- Sketch: anti-rimbalzo pulsanti, luminosità filtrata, display capovolto.

## v1
- Prima versione: cablaggio con fili, ora impostata nello sketch (data fissa riscritta a ogni avvio).
- Bug noto: dopo uno stacco di corrente l'ora va reimpostata modificando il codice; causa probabile la pila di backup del modulo RTC (non indagata ulteriormente).
