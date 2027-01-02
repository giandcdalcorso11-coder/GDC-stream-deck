# Compagno di giornata - documento di progetto (nome della conversazione: stream friend)

24 dic 2026 · @Gianluca Dal corso

**Versione:** 1\
**Ultimo aggiornamento:** 2026-12-24 12:40

## Vision

Uno schermetto da scrivania, per uso personale, che accompagna la giornata con frasi motivazionali e mostra cosa sta succedendo: Claude, stampa 3D, calendario, ora.

- **Completamente autonomo:** nessun pulsante, nessun click nell’uso quotidiano.
- **Online:** frasi e dati arrivano dalla rete.
- **Solo tipografia, in orizzontale** (direzione C).
- **Funziona anche a PC spento**, almeno con ora e frasi.

## Hardware e schermo

La scheda è una [Waveshare ESP32-C6-LCD-1.47](https://docs.waveshare.com/ESP32-C6-LCD-1.47) con pinheader, già acquistata.

| Elemento | Dato |
| --- | --- |
| Processore | RISC-V a 160 MHz, più un core a basso consumo |
| Memoria | 512 KB SRAM, 4 MB flash |
| Display | 1.47", 172 × 320, driver ST7789, usato a 320 × 172 |
| Radio | Wi-Fi 6 solo 2,4 GHz, Bluetooth LE |
| Altro | LED RGB (GPIO8), slot microSD, USB-C |
| Assenti | Touch e batteria integrata |

I [render](https://claude.ai/artifact/Nm4bYsvnEYJ9UzSzBoinbQ) sono nella tavola “Orizzontale”. Indicano lo stile, non sono codice per la scheda.

| Ora | Momento | Parola grande | Frase | Sfondo | Testo | LED |
| --- | --- | --- | --- | --- | --- | --- |
| 07:00 | Risveglio | SU, DAI | Un punto alla volta. | #FFE6C7 | #2A1C10 | #FFB14A |
| 10:30 | Allenamento | SPINGI | Fatica oggi, punto domani. | #B8321C | #FFFFFF | #FF3B1F |
| 19:00 | Sera | BEL LAVORO | Recuperare è allenarsi. | #2E2350 | #FFE9C2 | #C77D2E |
| 23:00 | Notte | z z z | A domani. | #07090F | #8C96B3 | #161B30 |

**Stand (più avanti):** supporto a morsetto da fissare allo stand del monitor del PC.

## Funzioni e architettura

Un unico server, quello che già parte con il PC per lo Stream Deck, serve sia lo Stream Deck sia la scheda.

```text
Claude Code, app aperte, calendario --+
                                      +--> server --+--> Stream Deck
Stampante Bambu Lab A1 ---------------+             +--> ESP32-C6 (Wi-Fi)
```

In ordine di priorità, lo schermo mostra:

| Priorità | Stato | A schermo | Fonte | Serve il PC |
| --- | --- | --- | --- | --- |
| 1 | Claude aspetta una risposta o un permesso | TOCCA A TE, LED lampeggiante | Hook di Claude Code | Sì |
| 2 | Impegno imminente | TRA 15 MIN | Google Calendar | No, con collegamento diretto |
| 3 | Stampa in corso | Percentuale e tempo residuo | Stampante in rete locale | No, con collegamento diretto |
| 4 | Attività al PC | CI STA LAVORANDO, MONTAGGIO | Hook, finestra in primo piano | Sì |
| 5 | Nessuna | Frase del momento | Archivio o AI | No |

- La scheda interroga un indirizzo del server (per esempio `/stato`) ogni pochi secondi.
- Senza server, la scheda mostra da sola ora e frasi salvate. Calendario e stampante richiedono un collegamento diretto o un servizio online.
- Le frasi si generano ogni notte, senza ripetizioni ravvicinate. Ipotesi: funzione programmata su Supabase.
- **Privacy:** al dispositivo arriva solo la categoria, mai titoli di finestre, nomi di file o contenuti.
- Token, password e codice di accesso della stampante restano fuori dal repo.

## Pipeline

Ogni step si chiude solo dopo una prova sulla scheda vera.

### Step 1: Schermo e orario

**Stato:** sketch scritto, da provare sulla scheda\
**Obiettivo:** le quattro schermate si alternano da sole in base all’ora presa via Wi-Fi.\
**Criterio di completamento:** testo leggibile dalla postazione e cambio corretto nei quattro momenti.

### Step 2: Analisi del server Stream Deck

**Stato:** fatto, in `server.py` versione 43 (`/stato` e `POST /api/claude-code/state`); da verificare sul PC dopo l'aggiornamento automatico e con la scheda (vedi `note/analisi-server.md`)\
**Obiettivo:** aggiungere un modulo separato senza toccare le funzioni attuali.\
**Criterio di completamento:** lo Stream Deck funziona come prima e `/stato` risponde.

### Step 3: Stati di Claude Code

**Stato:** da fare\
**Obiettivo:** gli hook aggiornano lo schermo quando Claude lavora, finisce o aspetta.\
**Criterio di completamento:** i tre stati compaiono in una sessione reale.

### Step 4: Stampante, calendario e app aperte

**Stato:** da fare\
**Obiettivo:** aggiungere le altre fonti con la tabella delle priorità.\
**Criterio di completamento:** ogni fonte provata; la lettura della A1 verificata con il firmware installato.

### Step 5: Frasi automatiche

**Stato:** da fare\
**Obiettivo:** frasi nuove ogni giorno, con riserva salvata sulla scheda.\
**Criterio di completamento:** frasi diverse in giorni consecutivi e funzionamento senza rete.

### Step 6: Stand a morsetto

**Stato:** rimandato\
**Obiettivo:** supporto stampato in 3D sullo stand del monitor.\
**Criterio di completamento:** scheda stabile, cavo USB-C ordinato, schermo ben visibile.

## Storico sessioni

### 2026-12-24 12:40: Ideazione e design

**Riepilogo:** definito il dispositivo, scelta la tipografia orizzontale e impostato il riuso del server Stream Deck.

**Cosa è stato fatto:** esplorazione delle funzioni, render di tre direzioni grafiche, versione orizzontale della direzione C, prima architettura.

**Decisioni prese:**

| Decisione | Alternative scartate |
| --- | --- |
| Nessun pulsante nell’uso | Interazione con il tasto BOOT |
| Solo tipografia, in orizzontale | Mascotte, pallone con espressioni, verticale |
| Un solo server per Stream Deck e scheda | Un secondo programma separato |

**File consegnati:** render grafici, questo documento.

### 2026-12-24: Sketch Step 1

**Riepilogo:** scritto lo sketch con le quattro schermate in orizzontale e la scelta del momento in base all'ora NTP.

**Cosa è stato fatto:** `progetti/stream-friend/software/stream_friend/` con sketch, `momento.h` (logica provata sul PC: tutti i cambi corretti) e `secrets.example.h` spostato lì. Orari 07:00, 10:30, 19:00, 23:00; ogni momento dura fino al successivo. Fuso Italia con ora legale. Wi-Fi con riconnessione non bloccante. LED a bassa luminosità.

**Decisioni prese:** libreria GFX Library for Arduino; font integrato scalato (da valutare un font migliore dopo la prova); tra 10:30 e 19:00 resta "Allenamento".

**Non verificato:** compilazione e pin/scostamento del display (presi dallo schema Waveshare, non provati). Lo step si chiude solo dopo la prova sulla scheda vera.

**File consegnati:** sketch e README del software.

### 2026-12-24: Mockup e OTA

**Riepilogo:** creati i mockup delle quattro schermate (`progetti/stream-friend/immagini/mockup-schermate.html`) e aggiunto l'aggiornamento via Wi-Fi.

**Cosa è stato fatto:** mockup A (sketch attuale) e B (frase su due righe): emerso che le frasi lunghe scendono a dimensione 1, proposta B in attesa di conferma. Aggiunto ArduinoOTA con nome e password in `secrets.h`, barra di avanzamento sullo schermo, istruzioni nel README del software.

**Decisioni prese:** il primo caricamento resta via USB, poi OTA; password OTA obbligatoria (errore di compilazione se manca).

**Angoli arrotondati:** lo schermo ha gli angoli arrotondati. Nello sketch margini `MARGINE_X`=20, `MARGINE_Y`=14 e `RAGGIO_ANGOLO`=18 (stima, da misurare sulla scheda); l'orario è stato spostato dentro l'area sicura. Mockup aggiornati con angoli e area sicura. La nitidezza dipenderà dalla scheda vera: giudizio rimandato alla prova.

**Brand book GDC:** ricevuti brand book e logo (`progetti/stream-friend/immagini/logo_gdc_master.svg`). Mockup C: palette del brand (Carta #F5F0E8, Nero caldo #1C1713, Blu #2B5F8E, Verde taglio #4A7C59, Sabbia #C8A96E, Giallo sole #E8C547), parola in grottesca bold, frase in serif corsivo, etichetta spaziata, due lineette del marchio. Associazione proposta: Risveglio=Carta, Allenamento=Blu (Athlete), Sera=Verde (Maker), Notte=Nero caldo; il Rosso (Life) resta per allarmi come "TOCCA A TE". Mockup D: schermata di avvio con logo. Scelta: C.

**Scelta grafica:** Gianluca ha scelto la C (brand book). Sketch aggiornato: palette del brand, font bitmap generati da Liberation Sans Bold e Serif Italic (equivalenti di Helvetica e Times, OFL) con scelta automatica della dimensione più grande che entra nei margini, etichetta spaziata, orario, due lineette, schermata di avvio col logo (bitmap 240×121), LED coi colori del brand. Layout simulato sul PC leggendo i font generati: parole e frasi entrano tutte (BEL LAVORO a 40 px, 262 px di larghezza).

**Non verificato:** OTA non compilato né provato sulla scheda; serve schema di partizioni con due slot app.

### 2026-12-24: Analisi del server (Step 2)

**Riepilogo:** letto `server.py` senza modificarlo; scoperto che gli stati di Claude (`idle/working/done/needs`) arrivano già al server dall'estensione di Edge. Preparata una proposta per `/stato`.

**Cosa è stato fatto:** `sviluppo/stream-friend/note/analisi-server.md` e `note/proposta-stato/` (modulo `stato.py`, test con 9 casi, patch di 3 modifiche a `server.py` provata su una copia in modalità demo).

**Decisioni prese:** alla scheda arriva solo una categoria da elenco fisso; `stato.py` separato e importato in modo protetto; niente modifiche a `server.py` finché non c'è l'ok, perché l'aggiornamento automatico porta ogni modifica sul PC.

**Aggiunta (stessa giornata):** Gianluca usa Claude solo da Edge; il progetto però deve funzionare anche per chi usa terminale e app. Preparati hook di Claude Code (`progetti/stream-friend/software/hook-claude-code/`) e supporto in `stato.py`/patch (`POST /api/claude-code/state`); provati end to end in demo, non in una vera sessione di Claude Code.

**Applicato (stessa giornata):** risposte di Gianluca: montaggio = DaVinci, stampa 3D = Bambu Studio; patch applicabile da me o dalla conversazione stream deck "al bisogno". Applicata da qui come v43, con il codice dentro `server.py` (un modulo separato non sarebbe stato scaricato dall'aggiornamento automatico della versione 42). Test: `note/test_stato.py` (17 casi) e prova end to end in demo con lo script degli hook. Non verificato sul PC reale né da Claude Code.

**Punti aperti (superati):** significato di "montaggio"? Chi applica la patch e alza `VERSION`?

### Punti aperti

- Lo Stream Deck è un Elgato o è autocostruito? In che linguaggio è il server?
- Il PC è Windows (da confermare)?
- Dove girano le funzioni a PC spento?
- Come ci si collega a una rete Wi-Fi nuova in trasferta, se serve portarlo con sé?

## Come ripartire in Claude Code

1. Questo documento sta in `sviluppo/stream-friend/documento-sessione-stream-friend.md` nel repo GDC-stream-deck.
2. Il server Stream Deck è già nel repo: `progetti/stream-deck-ipad/software/server.py`.
3. Apri Claude Code nella cartella e incolla il messaggio qui sotto.

```text
Leggi sviluppo/stream-friend/documento-sessione-stream-friend.md. Analizza il server dello Stream Deck
senza modificarlo e proponi dove aggiungere l'endpoint /stato. Poi prepara il primo
sketch per la Waveshare ESP32-C6-LCD-1.47: quattro schermate in orizzontale che
cambiano in base all'ora presa via Wi-Fi. Credenziali in un file escluso da git.
```
