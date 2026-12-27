# Documento di sessione: orologio da scrivania a clessidra

**Versione:** 0 (da compilare con i file dell'utente)

## Vision
Orologio da scrivania a clessidra fai da te, con Arduino Nano.

## Versioni
- **v1:** prima versione, con un piccolo bug.
- **v2:** bug risolto, 3 pulsanti in più, PCB personalizzata per l'Arduino Nano (pin comodi, 5V e GND moltiplicati), modelli 3D diversi.

## Pipeline
Da definire con i file e le informazioni dell'utente (documentare v1, v2, PCB, modelli 3D).

## Storico sessioni
- 2026-12-27: creata la struttura del progetto.
- 2026-12-27 (sessione orologio clessidra): ricevuti i modelli 3D v1 (base STEP, copertura 3MF), archiviati in `modelli-3d/v1/sorgenti/`. Bug v1 descritto dall'utente: allo stacco della corrente l'orologio non ritrova l'ora corretta e serve modificare il codice; ipotesi: batteria del modulo RTC scarica (da verificare con lo sketch). Fori per magneti sul bordo della base per chiudere la copertura. In attesa di sketch, PCB/schemi e foto della v1.
- 2026-12-27 (v1 software e schema): ricevuti sketch v1 (`sketch_nov4a.ino`, rinominato `orologio_clessidra_v1`), `matrici.h`, `matrici2.h`, schema elettrico KiCad (immagine). Archiviati in `software/v1/` e `hardware/schemi/`. **Causa del bug v1 individuata:** `rtc.adjust(DateTime(2026,12,22,19,0,0))` in `setup()` riscrive l'ora a ogni avvio; non è (solo) la pila. Soluzione: `if (rtc.lostPower()) rtc.adjust(DateTime(F(__DATE__),F(__TIME__)));`, da verificare nella v2. Compilati componenti.md (parziale), montaggio.md (v1: pin), funzionamento.md (v1 + bug). Da chiedere: modello esatto Nano, quantità/misure magneti, sorgente KiCad, foto, costi.
