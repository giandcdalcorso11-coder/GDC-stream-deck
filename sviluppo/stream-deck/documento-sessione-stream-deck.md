# Documento di Sessione — GDC Stream Deck

**Versione:** 22
**Ultimo aggiornamento:** 2027-01-02 12:00

## Vision

Trasformare un vecchio iPad Air 1 (iOS 12.5.8, 16 GB) in un pannello da scrivania collegato al PC Windows:
orologio, controllo di Spotify (app desktop) e pulsanti personalizzabili in stile Stream Deck. La pagina web
deve girare su Safari 12 (solo JavaScript ES5, CSS senza funzioni moderne) e la configurazione dei pulsanti
deve essere modificabile da file, senza toccare il codice. Il pannello deve restare sempre acceso in carica.

Ampliamento del 2026-11-27: il pannello mostra anche volume di sistema e per app, quattro stili grafici, pagine che cambiano
da sole col programma in primo piano (Claude, DaVinci Resolve, Bambu Studio) e, tramite un'estensione di Edge, limiti di
utilizzo, contesto e stato delle sessioni di Claude Code; si aggiorna da solo dal repository GitHub.

## Pipeline

Regola generale: ogni parte lato Windows va verificata su un PC Windows vero prima di considerarla chiusa,
perché finora è stata provata solo in modalità simulata su Linux.

### Step 1 — Prima versione (server + pagina)

**Stato:** completato

**Obiettivo:** server Python (solo libreria standard) e pagina ES5 con orologio, stato CPU/RAM, Spotify e pulsanti.

**Decisioni progettuali:** vedi storico sessioni (pagina web invece di app nativa; titolo finestra per leggere Spotify).

**Criterio di completamento:** pagina verificata in orizzontale e verticale (1024×768 e 768×1024), sintassi ES5 controllata con un parser.

**Note (cronologia dello step):**
- [2026-11-25] Prima versione scritta, provata su Linux in modalità simulata e caricata nel repo.

### Step 2 — Verifica su PC Windows

**Stato:** in corso

**Obiettivo:** confermare che sul PC Windows funzionino lettura di Spotify, tasti multimediali, scorciatoie e avvio programmi.

**Decisioni progettuali:** il server accetta POST solo con `Content-Type: application/json` (protezione da comandi inviati da altri siti).

**Criterio di completamento:** conferma dell'utente dopo la prova di: brano e artista corretti, tasti multimediali, almeno un pulsante per tipo (`hotkey`, `url`, `run`, `lock`).

**Note (cronologia dello step):**
- [2026-11-25] Da fare al primo avvio sul PC; nessun esito ancora.
- [2026-11-26] Revisione del codice Windows fatta a tavolino (nessun difetto trovato nelle chiamate ctypes, tasti e CPU/RAM), ma ancora non provato su Windows vero.
- [2026-11-26] Prova su PC Windows: l'utente conferma che il server parte e i pulsanti funzionano. Ancora da confermare: brano/artista di Spotify e tasti multimediali.
- [2026-11-26] L'utente conferma che Spotify (brano e artista) funziona.
- [2026-11-27] Dalle foto dell'iPad: brano letto correttamente e volume di sistema e di Spotify letti (60% e 100%); Edge e Discord restano spenti quando non usano l'audio (atteso). Non ancora confermati: tasti multimediali e controllo del volume in scrittura, Screen saver, scorciatoie di DaVinci e Bambu.

### Step 3 — Prova su iPad e avvio automatico

**Stato:** in corso

**Obiettivo:** verificare il pannello sull'iPad Air 1 reale (Safari 12), con Home, Blocco automatico su Mai e Accesso Guidato.

**Decisioni progettuali:** nessuna app nativa; si usa solo il collegamento Home creato da Safari (Condividi → Aggiungi a Home).

**Criterio di completamento:** il pannello resta aperto in carica e si ricollega da solo quando il PC si riaccende.

**Note (cronologia dello step):**
- [2026-11-25] Da fare.
- [2026-11-26] L'utente conferma: nessuna app nativa, solo collegamento Home da Safari.
- [2026-11-26] Pannello visto sull'iPad vero. Problemi: pagina vecchia da icona Home (cache; risolto aprendo da Safari) e rotazione errata (corretta, da confermare).
- [2026-11-27] Layout nuovo (due modalita' in orizzontale) visto in foto con la versione 1-2; la versione 3 e' stata pubblicata ma non ancora commentata. Da confermare: rotazione, animazione tra le modalita', Blocco automatico e Accesso Guidato.
- [2026-11-30] Pannello aggiunto alla Home dell'iPad (icona dedicata, nome 'Stream Deck'); trascinamento verso il basso per ricaricare e ricarica automatica quando il server si aggiorna. Confermato dall'utente: 'funziona tutto'. Transizioni morbide (scivolamento di schede e pulsanti, pagina che scorre di lato) e lista sessioni scorrevole col dito, confermate.
- [2026-12-20] Collegamento Home rifatto con l'indirizzo `http://pcgiandc.local:8080/`: dopo un nuovo avvio del PC si collega correttamente (confermato dall'utente). Il pannello a riposo ha ora i selettori di stile e luminosita'.

### Step 4 — Copertina Spotify (opzionale)

**Stato:** scartato

**Obiettivo:** mostrare la copertina del brano tramite le API di Spotify.

**Decisioni progettuali:** nessuna ancora (richiede di creare un'app sviluppatore Spotify).

**Criterio di completamento:** copertina visibile sul pannello.

**Note (cronologia dello step):**
- [2026-11-25] Proposto all'utente, non ancora deciso.
- [2026-11-26] L'utente: "mi basta il pannello cosi'": non si fa (si riprende solo se lo richiede).

### Step 5 — Pagine dei programmi (Claude, DaVinci Resolve, Bambu Studio)

**Stato:** in corso

**Obiettivo:** pulsanti utili e verificati per ogni programma, con cambio pagina automatico.

**Decisioni progettuali:** la pagina segue il programma in primo piano (`match` in `buttons.json`).

**Criterio di completamento:** l'utente conferma che pagina e scorciatoie funzionano in ciascun programma.

**Note (cronologia dello step):**
- [2026-11-26] Pagine inserite con tasti provvisori; da verificare le scorciatoie reali e cosa usa l'utente di Claude (app, sito o Claude Code).
- [2026-11-27] L'utente usa Claude Code sul sito in Edge: la pagina Claude diventa una vista con limiti e sessioni (vedi Step 8). Pagine DaVinci e Bambu ancora con tasti provvisori, da verificare nei programmi.
- [2026-11-29] Pagina Bambu Studio ridisegnata: griglia 3x3 (Salva con nome con tendina 'Salva', Aggiungi logo, Slice; Taglia, Colore, Misura; Sposta, Ruota, Scala). Confermato dall'utente: tutti i pulsanti funzionano e il logo si inserisce. Trackpad e rotella provati e scartati (inutili rispetto al mouse); pulsanti Supporti/Cuciture/Testo/Disponi/Orienta/Appoggia/Annulla/Ripeti rimossi; viste scartate (tasti 0-6 non funzionanti dal pannello, cubo di vista troppo lungo da automatizzare). Pagina DaVinci ancora da verificare.
- [2026-12-20] Pagina DaVinci ridisegnata (Seleziona, Lametta, Ritaglio = Trim; ghiere Timeline = Ctrl+rotella e Zoom = Alt+rotella; frecce fotogramma e Play/Pausa). Provata solo in simulazione: nessuna conferma dell'utente dentro DaVinci.

### Step 6 — Icona nell'area di notifica

**Stato:** in corso

**Obiettivo:** il server gira senza finestra visibile, con un'icona vicino a Bluetooth/Ollama/Spotify e un menu (apri pannello, mostra indirizzo, esci).

**Decisioni progettuali:** probabile `pystray` + `Pillow`, installati da `start.bat`.

**Criterio di completamento:** icona visibile nell'area di notifica e funzionante sul PC dell'utente.

**Note (cronologia dello step):**
- [2026-11-26] Richiesto dall'utente, non ancora iniziato.
- [2026-11-30] Non iniziato. Nel frattempo l'avvio automatico senza finestra e' coperto da installa_avvio.bat + start_hidden.vbs (collegamento nella cartella Esecuzione automatica; registro in server.log). L'icona nell'area di notifica resta facoltativa (pystray + Pillow).
- [2026-12-20] Realizzata (versioni 31-32): menu Apri il pannello, Copia indirizzo (IP e nome del PC), Mostra il registro, Riavvia, Esci; dipendenze installate da sole al primo avvio. Dal log l'icona risulta attiva; manca la conferma dell'utente di averla vista e usata.

### Step 7 — Aggiornamento automatico

**Stato:** in corso

**Obiettivo:** ricevere le nuove versioni senza reinstallare a mano.

**Decisioni progettuali:** controllo di `VERSION` su GitHub, installazione e riavvio automatici; l'estensione si ricarica da sola.

**Criterio di completamento:** una nuova versione pubblicata sul branch arriva sul PC e sull'iPad senza interventi manuali.

**Note (cronologia dello step):**
- [2026-11-27] Implementato e provato in locale; da provare con una vera pubblicazione dopo l'installazione di questa versione.
- [2026-11-27] Indirizzi di GitHub verificati dal lato di Claude (funzionano). L'utente ha scritto "non si aggiorna da solo" e poi "ok, aggiornato" senza dire se l'aggiornamento e' avvenuto in automatico: non confermato.
- [2026-11-28] Confermato dal PC dell'utente il problema di certificato (curl.exe come ripiego) e il ciclo di riavvii (corretto: si installa solo se la versione online e' piu' alta). Poi l'utente conferma 'aggiornato, funziona': l'aggiornamento automatico opera.
- [2026-11-30] Aggiunto avvio automatico con Windows (installa_avvio.bat). L'utente conferma che tutto funziona e si aggiorna. Punti noti: le pagine di buttons.json sono prese dalla versione online (le impostazioni restano); gli aggiornamenti arrivano dal ramo claude/intelligent-goodall-uozwj8: da spostare sul ramo principale quando sara' il momento; dopo un aggiornamento dell'estensione una scheda di Claude puo' richiedere F5.
- [2026-12-24] Repository riorganizzato: l'aggiornamento segue il ramo claude/affectionate-edison-tjv18y e la cartella progetti/stream-deck-ipad/software/ (versioni 36-37). Il vecchio ramo resta come ponte.
- [2026-12-20] Aggiornamenti 25-35 arrivati da soli sul PC (visibili nel log). L'estensione va pero' ricaricata a mano da edge://extensions dopo ogni versione nuova della cartella edge-extension (+ F5 sulle schede di Claude).

### Step 8 — Estensione di Edge (limiti, contesto e sessioni di Claude)

**Stato:** in corso

**Obiettivo:** vedere sul pannello i limiti di 5 ore e settimanali, e per ogni sessione di Claude Code in Edge nome, stato (sta rispondendo / finita / ferma) e contesto; toccando una sessione Edge la porta in primo piano.

**Decisioni progettuali:** estensione in modalita' sviluppatore con permessi dichiarati una sola volta; si inserisce da sola nelle schede aperte e si ricarica da sola quando cambia la versione; limiti dall'API interna del sito con ripiego sul testo della pagina.

**Criterio di completamento:** l'utente conferma che nomi, stati, contesto e limiti sono corretti e che il tocco cambia scheda.

**Note (cronologia dello step):**
- [2026-11-27] Estensione costruita e provata con pagine finte. L'utente conferma "ora i dati arrivano" (limiti, sessioni, contesto). Da affinare: nomi sessione (frasi di stato escluse), lettura dello stato "sta rispondendo" dal sito vero, scorrimento dell'elenco (ora circa 7 righe visibili).
- [2026-11-28/29] Nomi veri delle sessioni, gruppi dalla barra laterale, tipo (Claude Code / Chat / Progetto + nome), numero del desktop e punto di domanda arancione (serve una tua azione): confermati dall'utente (nomi e gruppi 'ora corretti'; pallino arancione 'ora funziona, prova completata'). Elenco ora scorrevole.
- [2026-11-30] Riconoscimento di tutte le sezioni di claude.ai (Design, Artefatti, Pianificate, Progetti...) dall'indirizzo; le chat di Claude Design hanno indirizzo /chat/...#page-... e vengono riconosciute da quello; il titolo della riga segue il titolo della scheda e si aggiorna. Confermato dall'utente ('aggiornato e funziona').

## Storico sessioni

### [2027-01-02 12:00] Anteprima vera nell'editor dei pulsanti (pannello versione 43)

**Riepilogo:** dopo la prima prova dell'editor l'utente ha chiesto un'anteprima completa della pagina e la visualizzazione degli stili; ora l'editor mostra il pannello vero in un riquadro, con le modifiche non salvate.

**Cosa e' stato fatto:** verificato che la voce "Editor dei pulsanti" nel menu dell'icona c'era gia' (versione 42; l'utente l'ha vista dopo il riavvio dall'icona). `index.html?preview=1` mette il pannello in modalita' anteprima: niente ricarica per versione, niente cambio pagina automatico, niente tocchi, luminosita' piena; riceve dall'editor (postMessage, stessa origine) le pagine correnti, lo stile e la pagina da mostrare. L'editor ha un riquadro scalato (1024x768 o 768x1024) con pulsanti per i quattro stili e le due posizioni; l'anteprima si aggiorna a ogni modifica. Provato con il browser: pagina DaVinci in stile Neon con il nome modificato e non salvato.

**Decisioni prese:** l'anteprima usa il pannello vero (non una copia disegnata) per essere sempre fedele; lo stile scelto nell'editor vale solo per guardare e non cambia quello dell'iPad.

**File consegnati/modificati:** `software/web/app.js` (modalita' anteprima), `software/web/editor.html`, `software/VERSION` (43), README e CHANGELOG del progetto, questo documento.

---

### [2026-12-27 21:00] Editor dei pulsanti (pannello versione 42)

**Riepilogo:** ultimo passo del piano per altri utenti: una pagina `/editor.html` per creare, modificare, spostare e nascondere pagine e pulsanti senza toccare i file; il salvataggio e' possibile solo dal PC.

**Cosa e' stato fatto:** `web/editor.html` a tre colonne (pagine, pulsanti con trascinamento, proprieta': nome, icona dalle icone del pannello, colore, azione: scorciatoia, tasto multimediale, indirizzo web, avvio programma, blocco Windows). Il server espone `/api/editor/data` e `/api/editor/save`: il salvataggio accetta solo da 127.0.0.1, valida pagine e pulsanti (identificativi, tasti riconosciuti, comandi multimediali, indirizzi http/https, programma indicato) e scrive in `buttons.user.json` (pagine di fabbrica modificate = sostituzioni, pagine nuove = aggiunte, `hidePages`), con copia `.bak`. Le sequenze avanzate (menu/mouse/finestre) si conservano se identiche a quelle esistenti, ma non si possono creare dall'editor (rifiutate dal server). Voce "Editor dei pulsanti" nel menu dell'icona e pulsante nella guida di primo avvio. Provato in simulazione con il browser: modifica del nome, aggiunta di un pulsante e di una pagina, salvataggio (file utente corretto), rifiuto di un tasto sconosciuto e di una sequenza nuova.

**Decisioni prese:**
- Contesto: l'azione "avvia programma" permette di far partire qualunque programma a chi tocca il pannello.
- Decisione: l'editor scrive solo dal PC stesso; l'avviso nel campo dell'azione lo ricorda. Le pagine speciali (Claude, ghiere DaVinci, griglia Bambu) restano modificabili nei pulsanti ma non nella disposizione.
- Da rivedere se: servono ghiere o sequenze create dall'utente (richiederebbe un editor dedicato) o se l'editor deve funzionare anche dall'iPad (richiederebbe un token obbligatorio).
- Non provato su Windows e sull'iPad con un salvataggio reale; la configurazione si ricarica da sola (comportamento esistente).

**File consegnati/modificati:** `software/web/editor.html` (nuovo), `software/web/setup.html`, `software/server.py`, `software/VERSION` (42), README e CHANGELOG del progetto, questo documento.

---

### [2026-12-27 19:30] Installatore guidato (pannello versione 41)

**Riepilogo:** terzo passo del piano per altri utenti: `installa.bat` porta un PC Windows dal solo download della cartella al pannello funzionante, aprendo alla fine la guida con il codice QR.

**Cosa e' stato fatto:** `installa.bat` in quattro passi: 1) Python 3 (controllo con `py -3`/`python`; se manca propone winget o apre la pagina di download), 2) `pystray` e `Pillow` con pip (facoltativo, se fallisce il pannello parte senza icona), 3) regola del firewall `GDC-StreamDeck` per la porta 8080 solo sulle reti private (conferma come amministratore, saltabile), 4) collegamento di avvio con Windows e prima partenza di `start_hidden.vbs`; la guida di primo avvio si apre da sola. Aggiunto a `UPDATE_PATHS`; README con la nuova procedura. **Non provato su Windows** (scritto e controllato solo a lettura: quoting del file batch, passaggi e messaggi da verificare su un PC pulito).

**Decisioni prese:**
- Contesto: l'installazione deve essere possibile a chi non conosce Python, firewall e cartelle di avvio.
- Decisione: un unico file batch (nessun programma da compilare) con messaggi in italiano senza accenti per evitare problemi di codifica; nome regola del firewall senza spazi per non complicare il passaggio dei virgolettati a PowerShell.
- Alternative scartate: programma unico `.exe` (per ora; rimandato a quando si distribuira' a molte persone).
- Da rivedere se: la porta viene cambiata dalle impostazioni (la regola del firewall e' fissa sulla 8080).

**File consegnati/modificati:** `software/installa.bat` (nuovo), `software/server.py` (`UPDATE_PATHS`), `software/VERSION` (41), README e CHANGELOG del progetto, questo documento.

---

### [2026-12-27 18:00] Pagina di primo avvio con codice QR (pannello versione 40)

**Riepilogo:** secondo passo del piano per altri utenti: al primo avvio il server apre sul PC una guida (`/setup.html`) con codice QR per l'iPad, passi per la Home, interruttore dell'avvio con Windows, percorso dell'estensione di Edge e cartella delle personalizzazioni.

**Cosa e' stato fatto:**
- `qr.py`: generatore di codici QR con la sola libreria standard (byte, correzione M, versioni 1-6, fino a 106 caratteri); verificato decodificando con OpenCV sei indirizzi di lunghezza diversa (da 1 a 104 caratteri).
- Server: `/api/setup/info` (indirizzi con IP e con nome del PC, QR in SVG, stato dell'avvio automatico, percorso dell'estensione), `/api/setup/autostart`, `/api/setup/copy`, `/api/setup/folder`, `/api/setup/done`: le azioni che cambiano il PC rispondono solo a richieste dal PC stesso (127.0.0.1). La guida si apre da sola una volta (impostazione `setupDone` in `buttons.user.json`); le installazioni gia' in uso risultano gia' completate (nessuna guida a sorpresa per chi ha gia' il pannello). Nuova voce nel menu dell'icona: "Impostazione guidata (QR per l'iPad)".
- Provato in simulazione (pagina, QR, attivazione e chiusura della guida); l'apertura automatica, l'avvio con Windows e la copia negli appunti non provati su Windows.

**File consegnati/modificati:** `software/qr.py` (nuovo), `software/web/setup.html` (nuovo), `software/server.py` (nuovi comandi, `qr.py` aggiunto agli aggiornamenti), `software/VERSION` (40), README e CHANGELOG del progetto, questo documento.

---

### [2026-12-27 16:30] Prodotto per altri utenti: impostazioni separate dalle pagine di fabbrica (pannello versione 39)

**Riepilogo:** discusso come rendere il pannello usabile da altri (pagine personalizzabili con schermate fisse, editor dei pulsanti, installazione guidata) e fatto il primo passo: le impostazioni e le modifiche dell'utente stanno ora in `buttons.user.json`, che gli aggiornamenti non toccano.

**Decisioni prese:**
- Contesto: il repository e' pubblico e altri potrebbero usare il pannello; oggi l'aggiornamento sovrascrive le pagine e l'installazione richiede molti passaggi manuali.
- Decisione: schermate fisse (orologio, CPU/RAM, Spotify, volumi, desktop, stili) e pagine per programma personalizzabili; moduli speciali (Claude con estensione, ghiere DaVinci, sequenza logo Bambu) come modelli pronti. Ordine di lavoro: 1) separazione file di fabbrica / file utente (fatto), 2) pagina di primo avvio con codice QR, 3) installatore guidato (`installa.bat`: Python, componenti, firewall sulle reti private, avvio automatico), 4) editor dei pulsanti su `/editor` solo dal PC, con token attivo di default (l'azione "avvia programma" permette di eseguire programmi), 5) in seguito un programma unico senza Python.
- Alternative scartate: versione con pagine tutte fisse e solo configurabile (troppo rigida); estensione di Edge sullo store (richiede una verifica; resta facoltativa e spiegata a parte).
- Da rivedere se: si decide di distribuire il pannello a molte persone (allora programma unico e store).

**Cosa e' stato fatto:** `buttons.user.json` con `settings`, `pages` (stesso id = sostituisce, nuovo id = aggiunge), `hidePages`, `desktop`/`volumeApps`; migrazione automatica delle impostazioni gia' presenti in `buttons.json` (porta, token, stile, percorso del logo); l'aggiornatore sostituisce `buttons.json` e conserva `buttons.json.bak`. Provato con un'installazione simulata (pagina nascosta, pagina sostituita, pagina aggiunta, aggiornamento che mantiene tutto).

**File consegnati/modificati:** `software/server.py`, `software/VERSION` (39), `README.md` del progetto (sezione "Personalizzare"), `CHANGELOG.md`, `.gitignore`, questo documento.

---

### [2026-12-27 15:00] Estensione di Edge spenta dopo l'aggiornamento (pannello versione 38)

**Riepilogo:** dopo gli aggiornamenti 36-37 il pannello mostrava "Estensione di Edge non collegata" perche' l'estensione risultava disattivata in Edge; riattivata dall'utente, ora funziona; l'aggiornatore non riscrive piu' i file identici.

**Cosa e' stato fatto:**

**Bug: estensione di Edge disattivata**

**Sintomo:** la pagina Claude del pannello diceva "Apri Edge con l'estensione installata" con due sessioni aperte.
**Causa:** non accertata. Ipotesi 1 (piu' probabile): l'aggiornamento ha riscritto anche i file dell'estensione e Edge, leggendoli a meta', l'ha spenta. Ipotesi 2: Edge disattiva da solo le estensioni in modalita' sviluppatore (dopo un suo aggiornamento o un riavvio).
**Fix applicato:** l'utente ha riattivato l'estensione in edge://extensions (funziona). In piu', l'aggiornatore salta i file il cui contenuto e' gia' identico (verificato con un'installazione simulata: manifest e web non toccati). Da rivedere se si ripresenta: leggere l'eventuale errore rosso sotto l'estensione in edge://extensions.

**File consegnati/modificati:** `progetti/stream-deck-ipad/software/server.py`, `VERSION` (38), questo documento.

---

### [2026-12-24 14:30] Riorganizzazione del repository e aggiornamento automatico dalla nuova cartella (pannello versioni 36-37)

**Riepilogo:** la conversazione madre "GDC desk accessorize - gestione" ha riorganizzato il repository (un solo repo pubblico, `progetti/` per chi costruisce e `sviluppo/` per il lavoro in corso): il codice del pannello e' ora in `progetti/stream-deck-ipad/software/` sul ramo `claude/affectionate-edison-tjv18y`, e l'aggiornamento automatico e' stato adattato per seguirlo senza interventi sul PC.

**Cosa e' stato fatto:**
- Ricevuto un messaggio dalla sessione madre con la nuova struttura. Il ramo condiviso conteneva una copia vecchia del codice (versione iniziale): sostituita con il codice aggiornato (versione 37), con le estensioni di Edge, i file `.bat`/`.vbs`, i mockup in `immagini/mockup/` e la guida aggiornata.
- Aggiornatore: ora legge `VERSION` e lo zip dalla cartella `progetti/stream-deck-ipad/software/` del ramo condiviso (impostazioni `updateBranch` e `updateSubdir` per cambiarli). Passaggio in due tempi per non lasciare il PC senza aggiornamenti: la versione 36, pubblicata sul vecchio ramo `claude/intelligent-goodall-uozwj8` (struttura vecchia), contiene il nuovo aggiornatore e puntera' al ramo condiviso, dove c'e' la versione 37. Il vecchio ramo resta fermo come ponte e non va piu' sviluppato.
- Privacy (il repository e' pubblico): il percorso personale del logo di Bambu Studio non sta piu' in `buttons.json` (segnaposto `{logoPath}`); il valore sta in `settings.logoPath`, che l'aggiornamento conserva, e viene ricavato automaticamente dalla copia locale al primo aggiornamento. Nessuna credenziale, token o indirizzo IP nei file.
- La cartella sul PC dell'utente resta "piatta" (server.py accanto a web/): l'aggiornamento copia i file dalla sottocartella del repository nella cartella gia' in uso, quindi collegamento di avvio e icona non vanno rifatti. Il collegamento serve rifarlo solo se si riscarica l'intero repository (allora punta a `software/start_hidden.vbs`).

**Decisioni prese:**
- Contesto: la sessione madre chiedeva di lavorare solo sul ramo condiviso, ma il PC dell'utente si aggiornava dal vecchio ramo.
- Decisione: sviluppare da ora sul ramo condiviso `claude/affectionate-edison-tjv18y`; il vecchio ramo serve solo come ponte (versione 36).
- Alternative scartate: spostare i file anche sul vecchio ramo (avrebbe interrotto l'aggiornamento automatico dei PC alla versione 35, che cercano `VERSION` nella radice).
- Da rivedere se: il ramo condiviso viene unito al ramo principale o rinominato (aggiornare `UPDATE["branch"]`).

**File consegnati/modificati:** `server.py` (aggiornatore con sottocartella e ramo, segnaposto logo), `buttons.json` (segnaposto, `logoPath`), `README.md`, `VERSION` (36 sul vecchio ramo, 37 sul ramo condiviso), questo documento (ora in `sviluppo/stream-deck/documento-sessione-stream-deck.md`).

---

### [2026-12-20 17:32] DaVinci con ghiere, icona nell'area di notifica, selettori a riposo e collegamento Home stabile (pannello versioni 25-35)

**Riepilogo:** pagina DaVinci ridisegnata con due ghiere (timeline e zoom come rotella del mouse con Ctrl/Alt), icona vicino all'orologio, selettori di stile e luminosita' a riposo, lettura piu' robusta di contesto e gruppi delle sessioni Claude, e problema "il server ha smesso di rispondere" risolto usando il nome del PC (`pcgiandc.local`) al posto dell'indirizzo IP.

**Cosa e' stato fatto:**
- Pagina DaVinci (view `dials`): in alto Seleziona (A), Lametta (B), Ritaglio (T = modalita' Trim, scelta confermata dall'utente); sotto due ghiere infinite a gesto circolare: Timeline = Ctrl + rotella (12 gradi per scatto), Zoom = Alt + rotella (20 gradi per scatto); in basso fotogramma indietro / Play-Pausa / fotogramma avanti (frecce). Nuovo endpoint `/api/keys` con lista bianca di combinazioni e al massimo 40 ripetizioni. Icone Lametta e Trim ridisegnate sul modello della barra di DaVinci. Ghiere con lo stile dei pulsanti del tema. Prima versione (frecce sinistra/destra per la timeline e Ctrl+=/Ctrl+- per lo zoom) scartata: la ghiera muoveva il cursore e lo zoom non funzionava.
- Pagina DaVinci provata solo in simulazione: dentro DaVinci non ancora verificata dall'utente (da controllare: direzione delle ghiere, Alt che non apra menu).

**Bug: contesto delle sessioni non letto dopo un cambio del sito**

**Sintomo:** l'utente riteneva che Claude avesse spostato il punto in cui si vede il contesto.
**Causa:** non accertata (non e' stato possibile aprire claude.ai da qui); la lettura cercava solo il testo "Contesto NN%".
**Fix applicato:** lettura estesa a frasi alternative, `aria-label`/`title` e barre di avanzamento, piu' diagnostica estesa (estensione 1.0.12). Non verificato dall'utente; nelle foto successive il contesto compariva (17, 11, 42).

**Bug: gruppo sbagliato nelle sessioni dopo un cambio della barra laterale**

**Sintomo:** le sessioni di "CIAK Stuff" comparivano sotto "153" e "UI".
**Causa:** probabile (non accertata): il codice prendeva la riga piu' vicina con carattere piu' piccolo, e nella nuova barra laterale ci sono contatori e sigle piccole.
**Fix applicato:** si preferisce l'intestazione apribile (`aria-expanded`) con carattere piu' piccolo; ripiego che ignora numeri e sigle di 1-2 lettere (estensione 1.0.13). Provato su una barra finta; conferma dell'utente non ricevuta.

**Bug: "Safari non puo' aprire la pagina, il server ha smesso di rispondere" / "PC non raggiungibile" dopo l'accensione del PC**

**Sintomo:** all'accensione del PC l'app sulla Home dell'iPad non si collegava; da Safari funzionava; rifare il collegamento sulla Home lo risolveva.
**Causa:** non accertata. Ipotesi 1: connessioni HTTP tenute aperte e riusate dopo lo spegnimento. Ipotesi 2: indirizzo IP del PC cambiato (il log pero' mostrava sempre 192.168.1.8).
**Fix applicato:** il server chiude la connessione a ogni risposta (versione 30); la schermata d'errore mostra l'indirizzo usato dalla pagina; log e icona mostrano anche l'indirizzo con il nome del PC (versione 35). L'utente ha rifatto il collegamento sulla Home con `http://pcgiandc.local:8080/` e riferisce che dopo un nuovo avvio del PC funziona. Causa esatta non determinata.

**Icona nell'area di notifica (versioni 31-32):** menu con Apri il pannello (anche doppio clic), Copia indirizzo (IP) e Copia indirizzo con il nome del PC, Mostra il registro, Riavvia (installa gli aggiornamenti: all'avvio il server li controlla sempre), Esci. `pystray` e `Pillow` si installano da soli al primo avvio (una volta sola, marcatore `.tray_pip_tried`); l'icona compare dopo il riavvio successivo. Difetto corretto: l'installazione bloccava il pannello per qualche minuto, ora l'icona parte in un thread a parte. Dal log l'icona risulta attiva.

**Selettori a riposo (versioni 33-34):** orologio e data piu' grandi (90 px), CPU e RAM piu' in basso e piu' piccoli; sopra l'orologio l'elenco Windows/Glass/Neon/DJ e sopra CPU/RAM tre cerchi (poca luce, media, piena), con il rettangolo che scivola. Prima versione scartata: i selettori erano pulsanti a se' e il tocco veniva letto anche dalla scheda (doppio cambio); ora sono solo indicatori e un tocco sulla scheda cambia un livello (come prima). Solo in modalita' a riposo.

**Decisioni prese:**
- Contesto: serviva dare un nome alla modalita' "ritaglio" di DaVinci. Decisione: Trim (T); alternativa Slip scartata dall'utente.
- Contesto: l'indirizzo con IP del collegamento Home dava problemi. Decisione: usare il nome del PC (`.local`). Da rivedere se: il router o Windows smettono di risolvere i nomi `.local` sull'iPad.

**File consegnati/modificati:** `server.py` (`/api/keys`, `jog_wheel`, `jog_keys`, connessioni chiuse, icona, `name_url`), `buttons.json` (pagina DaVinci), `web/app.js`, `web/style.css`, `web/index.html` (ghiere, selettori, icone, indirizzo nella schermata d'errore), `edge-extension/content.js` e `manifest.json` (1.0.13), `README.md`, `.gitignore`, `VERSION` = 35.

**Impatto su Vision/Pipeline:** Step 5 (DaVinci), Step 6 (icona) e Step 8 aggiornati.

---

### [2026-11-30 17:30] Sezione Design, avvio automatico, icona Home e scorrimento (pannello versioni 22-24)

**Riepilogo:** l'estensione riconosce ora ogni sezione di claude.ai (compreso Design) e ne segue i titoli; il pannello parte da solo con Windows, si aggiunge alla Home dell'iPad con ricarica trascinando, e la lista delle sessioni scorre col dito.

**Cosa e' stato fatto:**
- **Bug: le chat di Claude Design risultavano chat normali** — Sintomo: la sessione di Design compariva come "Chat". Causa: l'indirizzo e' /chat/<id>?artifact=...#page-... e l'estensione guardava solo il primo pezzo. Fix: riconoscimento da #page- (o da ?artifact= con la tela di disegno nella pagina); riconoscimento generico delle altre sezioni dal primo pezzo dell'indirizzo. Confermato dall'utente. Il titolo si aggiorna da solo dopo il primo prompt (si usa il titolo della scheda, non quello in alto a sinistra: da ricontrollare se serve l'altro).
- **Avvio automatico:** installa_avvio.bat crea il collegamento in Esecuzione automatica verso start_hidden.vbs (prova pyw, poi pythonw; il registro va in server.log). I due .bat sono stati aggiunti all'elenco dei file dell'aggiornamento automatico.
- **Home dell'iPad:** icona (griglia viola), nome "Stream Deck"; trascinando verso il basso dalla parte alta o da una zona libera la pagina si ricarica; ricarica automatica quando cambia la versione del server (con protezione contro i cicli).
- **Bug: lista delle sessioni che non scorre** — Sintomo: non scorreva con il tocco (nelle prove). Causa: lo scorrimento nativo dentro la pagina ridimensionata non e' affidabile (sull'iPad non verificato). Fix: scorrimento col dito fatto a mano con inerzia; il tocco sulla riga non scatta durante lo scorrimento. Confermato dall'utente.

**Decisioni prese:**
- Contesto: aggiornamenti futuri. Decisione: continuano dal ramo della sessione; da spostare sul ramo principale quando il progetto sara' stabile (altrimenti gli aggiornamenti si fermano se il ramo viene cancellato). Da rivedere se: il ramo viene unito o rimosso.
- Le pagine di buttons.json arrivano dalla versione online: modifiche locali ai pulsanti possono essere sovrascritte (copia in buttons.json.bak).

**File consegnati/modificati:** `server.py`, `web/app.js`, `web/style.css`, `web/index.html`, `web/icon.png`, `web/icon-512.png`, `edge-extension/*` (1.0.11), `start_hidden.vbs`, `installa_avvio.bat`, `rimuovi_avvio.bat`, `README.md`, `GDC-stream-deck.zip` (versione 24), `VERSION` (24).

---

### [2026-11-29 13:00] Pagina Claude completa, volume, tocco, pagina Bambu e transizioni (pannello versioni 8-21)

**Riepilogo:** dalla correzione di nomi/gruppi della pagina Claude si e' arrivati a: tipo conversazione e desktop, pallino arancione di richiesta, manopole per le app con audio, volume con aggancio ai 5, tocco piu' affidabile, nuova pagina Bambu Studio con pulsante logo e transizioni morbide tra pagine.

**Cosa e' stato fatto:**
- **Bug: nomi "Sessione" e gruppi sbagliati** — Sintomo: righe tutte "Sessione", gruppi come PYTHONW.EXE. Causa: il nome in alto e le intestazioni di gruppo sono testo con una freccia accanto (scartati), la fascia di ricerca era troppo in basso, il repository veniva confuso con nomi di branch/file. Fix: lettura del testo proprio degli elementi, fascia corretta, esclusi branch e file; titolo scheda = nome sessione; desktop riconosciuto dal titolo della finestra. Confermato dall'utente.
- Voce del tipo (Claude Code / Chat / Progetto + nome) a sinistra del desktop; "Recenti" resta il gruppo delle sessioni recenti. Progetto di una chat letto dai dati della conversazione (non verificato in modo esplicito dall'utente).
- **Pallino arancione "?"**: stato 'needs' riconosciuto da pulsanti di autorizzazione, opzioni selezionabili, finestre di dialogo. Prima versione non rilevava la domanda a scelta; versione piu' ampia confermata dall'utente.
- **Volume:** compaiono le app che usano l'audio (es. Rocket League, max 2 oltre alle fisse); i valori hanno un aggancio ai multipli di 5 (non solo di 5 in 5: scelta dell'utente).
- **Tocco:** i pulsanti scattano al rilascio anche con dito che scivola; zone di tocco piu' ampie. L'utente: "meglio il tocco".
- **Bambu Studio:** pulsante "Aggiungi logo" come sequenza (tasto destro > Aggiungi parte negativa > SVG > percorso > Invio); controllo di sicurezza sul numero di voci del menu. Funziona (confermato).
- **Transizioni (versione 21):** dopo il video dell'utente (dissolvenza quasi totale e ricomparsa di colpo) si e' passati a un'animazione in cui schede, pulsanti desktop e schede pagina scivolano nella nuova posizione (480 ms), la pagina a destra scorre di lato e il contenuto delle schede ricompare gradualmente. Provato su pagina simulata; da vedere sull'iPad.

**Decisioni prese:**
- Contesto: trackpad e rotella dello zoom per Bambu Studio. Decisione: scartati dopo la prova. Alternative scartate: mouse virtuale indipendente (richiede driver o iniezione di tocchi, non affidabile) e salto del puntatore sul pezzo. Da rivedere se: servono comandi che il mouse non offre.
- Contesto: viste di Bambu Studio. Decisione: non realizzate. Alternative scartate: clic sul cubo di vista (dipende da posizione e scala dello schermo). Da rivedere se: i tasti 0-6 funzionano con il puntatore sulla vista 3D.
- Transizione: scelta "morbida" (480 ms) con scivolamento dei pulsanti, deciso dall'utente.

**File consegnati/modificati:** `server.py`, `web/app.js`, `web/style.css`, `web/index.html`, `buttons.json`, `edge-extension/*` (1.0.9), `README.md`, `VERSION` (21).

---

### [2026-11-28 16:00] Aggiornamento automatico sistemato; nomi e gruppi (pannello versione 7)

**Riepilogo:** l'aggiornamento automatico ora funziona sul PC (confermato dall'utente, versione 5 installata) e la lettura di nomi e gruppi e' stata corretta dopo le foto dell'utente.

**Cosa e' stato fatto:**
- **Bug: aggiornamento fallito per certificato** — Sintomo: `CERTIFICATE_VERIFY_FAILED`, pannello fermo alla versione 2. Causa: Python sul PC non verifica il certificato di GitHub. Fix: ripiego su `curl.exe` (certificati di Windows, verifica mantenuta). Confermato.
- **Bug: ciclo di riavvii** — Sintomo: "Aggiornamento installato (versione 5)" ripetuto. Causa: copia in cache di GitHub del file VERSION piu' vecchia del pacchetto. Fix: si installa solo se la versione online e' piu' alta (versione 6).
- **Bug: nomi "Sessione" e gruppi sbagliati** — Sintomo: tutte le righe "Sessione", gruppi tipo PYTHONW.EXE. Causa (dalle foto): nome e intestazioni di gruppo sono testo seguito da un'icona freccia e venivano scartati; il repository veniva confuso con nome di branch/file. Fix: lettura del testo proprio dell'elemento, esclusi branch (claude/...) e file. Provato su pagina simulata, da confermare sul sito reale (estensione 1.0.4).
- Desktop: numeri mostrati sull'iPad (da confermare che siano giusti).

**File consegnati/modificati:** `server.py`, `edge-extension/content.js`, `manifest.json` (1.0.4), `VERSION` (7).

---

### [2026-11-28 15:30] Pagina Claude: nomi veri, gruppi, desktop (pannello versione 4)

**Riepilogo:** dalla foto dell'iPad (ancora con la grafica della versione 2) sono partite tre richieste: nomi veri delle conversazioni, numero del desktop accanto al gruppo, un solo evidenziatore al posto dei riquadri; implementate nella versione 4, non ancora verificate sul sito reale.

**Cosa e' stato fatto:**
- **Bug: tutte le sessioni si chiamano "Ambiente"** — Sintomo: ogni riga mostrava "Ambiente". Causa (probabile, non verificata sul sito): la lettura del nome prendeva un testo del pannello destro. Fix applicato: esclusi i testi a destra e le parole del pannello ("Ambiente", "Contesto"...); da confermare con la prossima lettura reale.
- **Gruppi dalla barra laterale di Claude Code** (GDC WEBAPP, CNC 2D, ...): l'estensione legge l'intestazione sopra la sessione (testo piu' piccolo delle righe); "Recenti" ripiega sul nome del repository. Euristica da confermare.
- **Numero del desktop** a destra dell'intestazione del gruppo: il server chiede a Windows su quale desktop sta la finestra di Edge (IVirtualDesktopManager + elenco dei desktop nel registro). Il collegamento finestra-di-Edge / finestra-di-Windows si impara quando quella finestra e' in primo piano (anche toccandola dall'iPad): all'inizio il numero compare solo per le finestre gia' visitate. Non testabile da qui: da provare su Windows.
- Righe senza sfondo; un solo riquadro arrotondato evidenzia la sessione dove sei (finestra attiva), con transizione. Elenco scorrevole.
- **Rettifica:** il riquadro verde/bianco della foto e' quello della versione 2; era gia' tolto nella versione 3, ma il PC non risulta aggiornato (aggiornamento automatico ancora da verificare, vedi la riga "Aggiornamento:" nella finestra del server).

**File consegnati/modificati:** `edge-extension/content.js`, `background.js`, `manifest.json` (1.0.3), `server.py`, `web/app.js`, `web/style.css`, `VERSION` (4).

---

### [2026-11-28 14:00] Allineamento del documento e punto della situazione

**Riepilogo:** il documento e' stato riallineato allo stato reale del progetto (step aggiornati, nuovo Step 8, Vision ampliata) e sono elencate le cose ancora da confermare o da fare.

**Cosa e' stato fatto:**
- Aggiornati gli step 2, 3, 4, 5, 7 con le conferme e i dubbi emersi dalle foto e dai messaggi dell'utente; Step 4 segnato "scartato"; aggiunto Step 8 (estensione di Edge); ampliata la Vision.
- Rettifica: la voce del 2026-11-27 21:00 era intitolata "Aggiornamento automatico confermato", ma l'utente aveva solo scritto "ok, aggiornato": non risulta confermato che l'aggiornamento sia avvenuto in automatico (vedi Step 7). La voce precedente non e' stata modificata.

**Stato attuale in breve:** pubblicata la versione 3 del pannello (layout a due modalita', pagina Claude con limiti/stati/contesto, tocco su sessione, contorni tolti). Provato solo in simulazione: animazione e layout su iPad, tasti multimediali e scrittura del volume su Windows, stato "sta rispondendo" sul sito vero.

**Cose aperte o da decidere:**
- Confermare la rotazione dell'iPad dopo la correzione.
- Verificare scorciatoie di DaVinci Resolve e Bambu Studio.
- Scorrimento dell'elenco sessioni oltre le circa 7 righe visibili.
- Eventuale rimozione dello sfondo grigio delle righe di sessione (chiesto all'utente, nessuna risposta).
- Step 6: icona nell'area di notifica (non iniziato).
- Mockup: pagine Claude e a riposo gia' nel codice; il mockup in artifact resta come riferimento.

**File consegnati/modificati:** `documento-sessione-gdc-stream-deck.md`

**Impatto su Vision/Pipeline:** Vision ampliata; step 2, 3, 4, 5, 7 aggiornati; nuovo Step 8.

---

### [2026-11-27 21:00] Aggiornamento automatico confermato e ritocchi grafici

**Riepilogo:** l'utente ha aggiornato il pannello alla versione 2 e ha chiesto di togliere i contorni nelle sessioni e il riquadro verde quando si preme un pulsante; fatto nella versione 3.

**Cosa e' stato fatto:**
- Controllo degli indirizzi usati dall'aggiornamento (`raw.githubusercontent.com` e `codeload.github.com` con il ramo `claude/intelligent-goodall-uozwj8`): rispondono correttamente; l'utente ha poi aggiornato (probabile causa: non era ancora stato installato lo zip con l'aggiornamento automatico).
- Tolto il contorno della sessione attiva (ora sfondo piu' marcato) e il riquadro verde di conferma sui pulsanti (resta solo uno scossone in caso di errore).

**File consegnati/modificati:** `web/style.css`, `VERSION` (3), `documento-sessione-gdc-stream-deck.md`

---

### [2026-11-27 20:10] Nuovo layout portato nel codice (versione 2 del pannello)

**Riepilogo:** il layout approvato nel mockup (due modalita' in orizzontale, CPU/RAM a manopola, musica ridotta, comandi desktop riordinati, pagina Claude con limiti, stati e contesto) e' stato inserito nel codice vero e pubblicato con VERSION 2; provato in simulazione, non ancora sull'iPad.

**Cosa e' stato fatto:**
- `web/style.css` e `web/app.js` riscritti: colonna sinistra/destra in flex (la transizione di larghezza funziona su Safari 12, quella delle griglie no), modalita' `idle` (sinistra 880 px, destra 104 px con icone pagina e 5 pulsanti) e `app` (sinistra 360 px); cambio pagina automatico dal programma in primo piano con dissolvenza e animazione della larghezza.
- CPU/RAM: due mini manopole non usabili; musica senza tasto muto; manopola del volume piu' grande al centro a riposo.
- Comandi desktop: ordine e dimensioni da `buttons.json` (`flex`, `appOrder`, `appSpan`): a riposo e in verticale precedente/successivo grandi a sinistra; con un programma nuovo/chiudi/panoramica sopra e precedente/successivo grandi sotto.
- Pagina Claude: limiti a manopola compatti con titolo e orario, righe grandi per le sessioni (stato a tre puntini/spunta/cerchio vuoto e contesto a manopola, arancione da 70% e rosso da 85%); tocco su una riga = Edge porta la scheda in primo piano.
- Server: le pagine espongono `icon` e `view`, i pulsanti `flex`/`appOrder`/`appSpan`.
- Provato con Playwright (dati finti inviati come farebbe l'estensione): modalita' a riposo nei quattro stili, passaggio a Claude, ritorno, verticale, cambio pagina automatico dal programma, comando di focus per Edge; nessun errore in console; sintassi ES5 valida.

**Bug: i comandi desktop diventavano strisce sottili con un programma attivo**

**Sintomo:** nella modalita' con programma i cinque pulsanti erano larghi pochi pixel.
**Causa:** `width: 0` della riga a riposo (flex) ereditato dalla griglia della modalita' con programma.
**Fix applicato:** `width: auto` in modalita' con programma; verificato con screenshot.

**Decisioni prese:**
- Contesto: layout orizzontale con due modalita'.
- Decisione: modalita' dedotta dalla pagina (Predefinito = riposo); in verticale resta un solo layout.
- Da rivedere se: sulle righe delle sessioni servisse scorrere (ora ne entrano circa 7 e le altre restano nascoste).

**Limiti noti:** l'animazione e il layout vanno visti sull'iPad vero (Safari 12); l'elenco sessioni non scorre; resta da confermare che l'estensione legga bene lo stato "sta rispondendo" sul sito vero.

**File consegnati/modificati:** `web/style.css`, `web/app.js`, `web/index.html`, `server.py`, `buttons.json`, `VERSION`, `README.md`, `documento-sessione-gdc-stream-deck.md`

**Impatto su Vision/Pipeline:** Step 5 aggiornato.

---

### [2026-11-27 19:50] Aggiornamento automatico, stato delle sessioni e nuovo layout (mockup)

**Riepilogo:** dopo le prove sull'iPad con dati veri e' stato aggiunto l'aggiornamento automatico (server ed estensione), l'estensione legge lo stato di risposta di ogni sessione, ed e' stato disegnato nel mockup il nuovo layout orizzontale (colonna sinistra fissa, colonna destra con le pagine) con la pagina Claude rifatta; il codice dell'interfaccia non e' ancora cambiato.

**Cosa e' stato fatto:**
- Aggiornamento automatico: il server controlla `VERSION` su GitHub (repository pubblico) all'avvio e ogni 5 minuti, scarica lo zip del branch, valida `server.py`, sostituisce i file (mantiene porta, token e stile; copie `.bak`) ed esce con codice 75; `start.bat` e `start_hidden.vbs` lo rilanciano. L'estensione si ricarica da sola se la versione sul disco cambia. Provato in locale con un "GitHub finto" (file://): installazione, impostazioni mantenute, secondo avvio "aggiornato".
- Estensione 1.0.2: stato per sessione (`working` / `done` finche' non la guardi / `idle`) dalla frase "Claude sta rispondendo"; nome sessione senza frasi di stato ne' nomi di branch.
- Mockup: colonna sinistra (orologio, CPU/RAM, musica, volume, comandi desktop) e colonna destra (schede + pagina a tutta altezza); pagina Claude con due manopole non usabili per i limiti, righe grandi per le sessioni con stato (tre puntini che saltano / spunta verde / cerchio vuoto) e contesto a manopola a destra.

**Bug: i nomi delle sessioni erano frasi di stato**

**Sintomo:** nelle etichette comparivano "Claude sta rispondendo" e "Claude ha terminato la risposta", e un nome di branch.
**Causa:** la lettura del nome prendeva il primo testo nella barra in alto, che include queste frasi.
**Fix applicato:** le frasi di stato e i nomi `claude/...` vengono scartati e si preferisce il testo dentro un pulsante; provato solo con pagine finte, da confermare sul sito vero.

**Decisioni prese:**
- Contesto: aggiornare a mano (scaricare, cancellare, reinstallare) era troppo laborioso.
- Decisione: aggiornamento automatico dal branch di sviluppo `claude/intelligent-goodall-uozwj8` del repository pubblico.
- Alternative scartate: `git pull` (richiede Git installato); token di accesso (inutile con repository pubblico).
- Da rivedere se: il repository diventa privato o il branch cambia (impostabile con `updateBranch` in `settings`); chi puo' scrivere sul branch puo' far eseguire codice sul PC (disattivabile con `autoUpdate: false`).
- Contesto: righe troppo piccole nella pagina Claude.
- Decisione (da confermare nel mockup): layout orizzontale diviso in due colonne.

**File consegnati/modificati:** `server.py`, `VERSION`, `start.bat`, `start_hidden.vbs`, `edge-extension/*`, `README.md`, `mockup/pannello.html`, `documento-sessione-gdc-stream-deck.md`

**Impatto su Vision/Pipeline:** nuovo Step 7 (aggiornamento automatico); Step 5 aggiornato.

---

### [2026-11-27 17:30] Estensione di Edge per limiti, contesto e sessioni di Claude

**Riepilogo:** costruita l'estensione di Edge che manda al pannello limiti di utilizzo, contesto e sessioni di Claude Code aperte, con passaggio in primo piano dall'iPad; provata con pagine finte di claude.ai, non ancora sul sito vero.

**Cosa e' stato fatto:**
- Estensione MV3 (`edge-extension/`): schede di claude.ai, nome sessione, progetto (repository), contesto (%), limiti 5 ore e settimana (API interna del sito, poi lettura del testo come ripiego), popup con stato e diagnostica. Permessi tutti dichiarati nel manifest (una sola autorizzazione all'installazione).
- Server: `/api/ext/state`, `/api/ext/poll` (richiesta lunga), `/api/claude/focus`; stato Claude dentro `/api/state`.
- Pagina Claude sull'iPad: barre dei limiti con orari di azzeramento, righe per finestra di Edge con le sessioni e il loro contesto (arancione da 70%, rosso da 85%).

**Bug: i comandi per l'estensione andavano persi**

**Sintomo:** toccando una sessione la scheda non cambiava.
**Causa:** una richiesta lunga rimasta appesa (client ormai chiuso) prendeva il comando dalla coda e non riusciva a consegnarlo.
**Fix applicato:** i comandi restano in coda finche' l'estensione non li conferma (`ack`), con id e scadenza; verificato con Chromium e pagine finte: cambio scheda in meno di 1 s.

**Decisioni prese:**
- Contesto: l'utente usa Claude Code sul sito (Edge), quindi nessun log locale.
- Decisione: estensione in modalita' sviluppatore; i limiti si leggono dall'API interna del sito (non documentata) con ripiego sul testo della pagina Utilizzo.
- Alternative scartate: Edge con porta di debug (profilo separato).
- Da rivedere se: il sito cambia API o testi (la diagnostica dell'estensione serve a correggere); contesto disponibile solo per le sessioni con scheda aperta e pannello laterale visibile.

**Limiti noti:** non provata sul sito vero; l'endpoint dei limiti e le regole per nome sessione, progetto e contesto sono dedotti dagli screenshot; le chat normali non mostrano un contesto.

**File consegnati/modificati:** `edge-extension/*`, `server.py`, `buttons.json`, `web/app.js`, `web/style.css`, `README.md`, `mockup/pannello.html`, `GDC-stream-deck.zip`, `documento-sessione-gdc-stream-deck.md`

---

### [2026-11-26 20:05] Prime prove sull'iPad: cache, rotazione, Edge e pagina Claude

**Riepilogo:** dopo le prime prove su iPad vero sono stati corretti cache vecchia e rotazione dello schermo, sono stati messi Edge al posto di Chrome e il cambio pagina legato al titolo della finestra, ed e' stata disegnata (solo mockup) la pagina Claude con utilizzo e sessioni.

**Cosa e' stato fatto:**

**Bug: dopo l'aggiornamento il pannello mostrava il layout vecchio senza pulsanti**

**Sintomo:** solo data, ora, CPU/RAM e Spotify, nessun pulsante.
**Causa:** probabile: l'iPad riusava i file vecchi (cache dell'icona Home) mentre il server nuovo mandava la configurazione nuova; non verificato direttamente.
**Fix applicato:** il server aggiunge una versione ai file collegati in `index.html`; l'utente ha poi visto il pannello corretto (dopo aver svuotato la memoria dell'iPad).

**Bug: dopo una rotazione la pagina era compressa, poi piccola e a sinistra**

**Sintomo:** in verticale pagina compressa in alto; tornando in orizzontale circa il 60% dello schermo.
**Causa:** probabile: dopo la rotazione iOS fornisce misure della finestra vecchie o in ritardo e la scala veniva calcolata su quelle. Non riprodotto (solo su iPad vero).
**Fix applicato:** orientamento da `window.orientation`, misure corrette se scambiate, ricalcolo ripetuto dopo 120/400/900/1800 ms; in simulazione (Chromium) tutto ok, **da confermare sull'iPad**.

- Volumi: Edge (`msedge.exe`) al posto di Chrome. Pagina Claude attiva solo con Edge in primo piano e "Claude" nel titolo (`matchTitle`).
- Tocco su CPU/RAM per la luminosita' ora funziona su iOS (`cursor: pointer`).
- Mockup pagina Claude: barre utilizzo (5 ore, settimana) e sessioni per finestra di Edge.

**Decisioni prese:**
- Contesto: l'utente usa Claude Code sul sito in Edge, non in locale.
- Decisione: utilizzo e sessioni richiedono un'estensione di Edge installata in modalita' sviluppatore; token in tempo reale non disponibili dal sito.
- Alternative scartate: lettura di log locali (non esistono per il sito); Edge con porta di debug (richiederebbe un profilo separato e farebbe perdere gli accessi).
- Da rivedere se: l'utente passa a Claude Code in locale (log disponibili) o non vuole l'estensione.

**File consegnati/modificati:** `server.py`, `buttons.json`, `web/app.js`, `web/style.css`, `mockup/pannello.html`, `GDC-stream-deck.zip`, `documento-sessione-gdc-stream-deck.md`

---

### [2026-11-26 19:10] Nuova interfaccia (stili, volume, pagine) portata nel codice vero

**Riepilogo:** il layout deciso nel mockup (4 stili, slider/fader/manopole, volume per app, comandi desktop fissi, pagine che cambiano col programma in primo piano) e' stato inserito in server e pagina, provato in modalita' simulata su Linux ma non ancora su Windows e iPad veri.

**Cosa e' stato fatto:**
- Mockup in artifact aggiornato piu' volte con l'utente: disposizione orizzontale/verticale, pagina base (YouTube, Gestione attivita', Screen saver, Mostra desktop, Screenshot), CPU/RAM in scheda piccola, comandi desktop grandi e sempre visibili, schede pagina (Predefinito, Claude, DaVinci, Bambu Studio), manopole con gesto circolare.
- Server: volume di sistema e per app (Core Audio via ctypes, thread dedicato), programma in primo piano e scelta automatica della pagina, azione `saver`, `/api/volume`, nuova struttura di `buttons.json`.
- Pagina riscritta in ES5 e CSS senza `gap` nei flex (non supportato da Safari 12): stage 1024x768 / 768x1024 adattato alla finestra; tocco sull'orologio cambia stile, tocco su CPU/RAM la luminosita'.
- Provato in simulazione (Playwright): cambio pagina automatico, gesto circolare sul volume (42% -> 75% arrivato al server), pressione pulsanti, quattro stili in entrambi gli orientamenti, nessun errore in console; sintassi ES5 verificata con acorn.

**Decisioni prese:**
- Contesto: servivano comandi desktop sempre visibili ma grandi.
- Decisione: riga fissa sopra le schede pagina; i pulsanti di ogni pagina sotto.
- Alternative scartate: comandi desktop piccoli nella striscia (richiesta di invertire poi annullata dall'utente).
- Da rivedere se: i pulsanti di pagina risultano troppo bassi sull'iPad vero.
- Decisione: nessuna app nativa, solo collegamento Home da Safari (Step 3).
- Nota: tasti di Claude, DaVinci e Bambu sono provvisori; stile GDC Stuff rimandato; animazioni rimandate.

**Limiti noti:** volume (sistema e per app) scritto senza poterlo provare su Windows; `pointer events` assenti su iOS 12, quindi nella pagina si usano gli eventi touch (provati solo con mouse simulato); l'icona nell'area di notifica del PC non e' ancora stata fatta.

**File consegnati/modificati:** `server.py`, `buttons.json` (nuova struttura), `web/index.html`, `web/style.css`, `web/app.js`, `README.md`, `mockup/pannello.html`, `GDC-stream-deck.zip`, `documento-sessione-gdc-stream-deck.md`

**Impatto su Vision/Pipeline:** aggiunti Step 5 (pagine Claude/DaVinci/Bambu) e Step 6 (icona nell'area di notifica); Step 2 e 3 aggiornati.

---

### [2026-11-26 09:00] Prima prova su Windows riuscita

**Riepilogo:** l'utente ha avviato il server sul PC Windows e ha confermato che il server funziona e i pulsanti funzionano; restano da provare Spotify e tasti multimediali.

**Cosa è stato fatto:**
- Consegnato lo zip del progetto per il PC; prova eseguita dall'utente.
- Step 2 portato a "in corso" (parte confermata dall'utente, il resto da verificare).

**File consegnati/modificati:** `documento-sessione-gdc-stream-deck.md`

**Impatto su Vision/Pipeline:** Step 2 in corso.

---

### [2026-11-26 08:10] Revisione del codice per Windows e rafforzamento del server

**Riepilogo:** letti `server.py` e `web/` per cercare problemi su Windows/iOS 12 e aggiunte due protezioni al server; l'utente ha confermato che sull'iPad si userà solo il collegamento Home da Safari.

**Cosa è stato fatto:**
- Revisione di `server.py`, `web/app.js`, `index.html`, `style.css`, `start.bat`, `start_hidden.vbs`: chiamate ctypes, tasti, calcolo CPU, compatibilità ES5/CSS con Safari 12 e `pythonw` senza console risultano corretti leggendo il codice (non provati su Windows).

**Bug: i comandi potevano essere inviati da qualsiasi sito aperto in un browser sulla stessa rete**

**Sintomo:** nessuno osservato; rischio trovato in revisione. Un POST a `/api/press` con tipo `text/plain` veniva accettato e il corpo letto come JSON.
**Causa:** il server non controllava il `Content-Type`, quindi una pagina esterna poteva inviare la richiesta senza controllo preventivo del browser (CORS). Con token vuoto (impostazione predefinita) bastava conoscere l'indirizzo e l'`id` di un pulsante.
**Fix applicato:** i POST senza `application/json` ricevono 415; corpo massimo 4096 byte (413). Verificato su Linux in modalità simulata: JSON 200, `text/plain` e senza tipo 415.

- Aggiunto "advertisement" ai titoli considerati inattivi, per non mostrare "Advertisement" come brano (ipotesi, da verificare su Spotify vero).

**Decisioni prese:**
- Contesto: lo Step 3 prevedeva avvio sull'iPad.
- Decisione: nessuna app nativa, solo collegamento Home da Safari.
- Alternative scartate: app nativa.
- Da rivedere se: serve l'avvio automatico dopo il riavvio dell'iPad (con questa scelta non è possibile).

**File consegnati/modificati:** `server.py`, `documento-sessione-gdc-stream-deck.md`

**Impatto su Vision/Pipeline:** Step 2 e Step 3 aggiornati (decisioni e note).

---

### [2026-11-26 07:31] Dall'analisi di PhoneBox al pannello per iPad nel repo GDC-stream-deck

**Riepilogo:** PhoneBox (ersinkoc/phonebox) non gira su iPhone 6 e iPad Air 1 (iOS 12), quindi è stato scritto un pannello web su misura per l'iPad Air 1 con orologio, Spotify e pulsanti, poi spostato nel nuovo repo GDC-stream-deck.

**Cosa è stato fatto:**
- Analisi di compatibilità di PhoneBox

**Bug: PhoneBox non utilizzabile su iPhone 6 e iPad Air 1**

**Sintomo:** né l'app né il pannello web di PhoneBox funzionano su iOS 12.
**Causa:** l'app ufficiale è solo Android 5+; il companion iOS è sperimentale e richiede iOS 16+; il pannello web usa `?.` (circa 400 volte), `??`, `replaceAll`, `@container`, `color-mix` e altro, non supportati da Safari 12. Dedotta leggendo il codice, non provata su un dispositivo vero.
**Fix applicato:** nessuno su PhoneBox; si è scelto un pannello nuovo (vedi Decisioni).

- Pannello scritto: `server.py` (Python, libreria standard, HTTP sulla rete locale), pagina ES5 in `web/`, pulsanti in `buttons.json` (azioni `hotkey`, `media`, `url`, `run`, `lock`; l'iPad può eseguire solo pulsanti presenti nel file; token opzionale).
- Spotify letto dal titolo della finestra di Spotify.exe; controlli via tasti multimediali di Windows.
- Provato su Linux in modalità simulata (`PANEL_DEMO=1`), con screenshot in orizzontale e verticale e controllo ES5 con acorn.
- Spostato dal repo GDC-DASHBOARD (branch `claude/intelligent-heisenberg-nspzk5`) a GDC-stream-deck (branch `main`, repo prima vuoto); la copia in GDC-DASHBOARD è stata cancellata su richiesta.
- Consigli su uso sempre in carica: consumo stimato di 3-4 kWh al mese (stima, non misura); rischio principale è l'usura della batteria del 2013 perché iOS 12 non ha la ricarica ottimizzata; lo schermo LCD non ha burn-in.

**Decisioni prese:**
- Contesto: PhoneBox non è utilizzabile sull'iPad e l'utente vuole Spotify, orologio e pulsanti personalizzabili.
- Decisione: pagina web ES5 servita da un server Python sul PC Windows, aperta in Safari e aggiunta alla Home.
- Alternative scartate: app nativa (iOS 12 non è supportato dagli strumenti attuali); polyfill/transpiling del pannello PhoneBox (circa 4,4 MB di codice, il progetto non lo prevede); Duet Display e Spacedesk (non erano la richiesta, solo citati).
- Da rivedere se: l'iPad viene sostituito con un dispositivo con iOS recente, o servono funzioni che la lettura via titolo finestra non dà (copertina, posizione nel brano).

**Limiti noti:** l'avvio automatico all'accensione non è possibile su iOS 12 (serve toccare l'icona dopo un riavvio); le parti Windows non sono ancora state provate su un PC Windows vero.

**File consegnati/modificati:**
- Creati nel repo GDC-stream-deck: `server.py`, `buttons.json`, `start.bat`, `start_hidden.vbs`, `README.md`, `web/index.html`, `web/style.css`, `web/app.js`, `documento-sessione-gdc-stream-deck.md`
- GDC-DASHBOARD: aggiunta e poi rimossa la cartella `ipad-panel/` (commit nella cronologia del branch)

---
