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
- 2026-12-27 (foto/video v1, correzione diagnosi): **corretta la diagnosi del bug.** L'utente aveva già provato `if (rtc.lostPower()) rtc.adjust(compilazione)` e l'ora si perdeva comunque: il problema è quindi hardware (pila di backup del DS3231 scarica/non a contatto, oppure modulo con circuito di ricarica incompatibile con CR2032 non ricaricabile, o modulo clone). La data fissa in `setup()` è solo un workaround. Da fare: misurare la pila, provare LIR2032 o rimuovere il circuito di ricarica; poi annotare l'esito. Confermato: Arduino Nano Every. Ricevuti 2 foto e 2 video v1 (video compressi 540p in `immagini/`). Dal modello STEP: 14 fori Ø3,2-3,4 mm a z=-36,8 sul bordo (probabili fori magneti, profondità da confermare). Moduli montati su distanziali stampati, potenziometro sul lato, copertura a guscio aperto.
- 2026-12-27 (chiarimenti): la v1 non ha PCB né progetto KiCad (lo schema è solo la documentazione dei collegamenti; 5V e GND moltiplicati saldando i cavi tra loro). **Decisione:** nessuna ulteriore prova sulla pila/RTC della v1; il bug resta documentato come noto (serviva anche a raccontare la storia del prodotto) e si passa alla v2. Prossimo: ricevere i file v2.
- 2026-12-27 (v2): ricevuti sketch v2 (file originale rinominato in `orologio_clessidra_v2`, `matrici.h` e `matrici2.h` identici alla v1), progetto KiCad della shield per Nano Every (sch, pcb, pro; il .kicad_prl non archiviato), 3MF di stampa v2 con base e copertura (nomi personali tolti dai file). Pulsanti: SU D11, GIÙ D7, MENU A1 (pull-up interno), su millefori avvitata alla base. La v2 risolve il bug con il menu per impostare l'ora da pulsanti + `lostPower()`. PCB ~60×40 mm, 2 strati, header 4×1x15, 2×1x10, 2×1x04, 1×1x02, 5V/GND ripetuti. Archiviato in `software/v2/`, `hardware/pcb/`, `modelli-3d/v2/`. Compilati montaggio, funzionamento, componenti, changelog (v2). Da fare: foto v2, Gerber, costi, STL, conferma del comportamento dell'ora nella v2 e dettagli viti/millefori.
- 2026-12-27 (dettagli v2): nella v2 l'ora inizialmente resta corretta; i pulsanti servono per correggerla se serve. Nessuna foto della v2 disponibile. Viti per la millefori: di recupero, piccole (probabilmente M1). Pulsanti: Garosa 6×6×15 mm (confezione da 100, 15,60 €). Costi degli altri componenti: "da inserire". Aggiunti nel README del progetto i contatti dell'autore (email e Instagram), scelta esplicita dell'utente: rispondono personalmente, nessuna IA.
