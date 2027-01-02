# Analisi di server.py per l'endpoint /stato

> **Aggiornamento:** proposta applicata nella versione 43 di `server.py` (ok di Gianluca: "entrambe al bisogno"). Il codice sta dentro `server.py` e non in un modulo a parte: l'aggiornamento automatico scarica solo i file dell'elenco del server *in esecuzione*, quindi un file nuovo non sarebbe arrivato al primo aggiornamento e `/stato` sarebbe rimasto spento. Le prove sono in `test_stato.py` (17 casi). Il resto di questo documento descrive l'analisi e la proposta originali.

Letto `progetti/stream-deck-ipad/software/server.py` (versione 42), **senza modificarlo**.

## Com'è fatto
- Solo libreria standard di Python (`ThreadingHTTPServer`), porta 8080, un thread "sampler" che ogni secondo aggiorna `STATE` (Spotify, CPU/RAM, programma in primo piano, pagina del pannello scelta).
- Accesso: se in `settings.token` c'è un token, ogni richiesta deve avere `?t=<token>` (`_authorized`).
- `GET /api/state` restituisce già tutto, **compresi titoli di schede, nomi di sessioni e brani**: non va mai dato alla scheda (privacy).
- **Gli stati di Claude esistono già.** L'estensione di Edge legge le schede di claude.ai (anche Claude Code sul web) e manda a `POST /api/ext/state` lo stato di ogni scheda: `idle`, `working`, `done`, `needs`. Finiscono in `CLAUDE["tabs"][i]["status"]`. Quindi il punto 1 (TOCCA A TE) e il punto 4 (Claude lavora) della tabella priorità si possono coprire senza hook di Claude Code, finché si usa Claude in Edge. Restano fuori Claude Code da terminale e l'app desktop.
- Il programma in primo piano diventa l'id di una pagina (`resolve` = DaVinci, `bambu` = Bambu Studio, `claude`, `default`) in `STATE["profile"]`: è già una categoria sicura da mostrare.

## Attenzione: aggiornamento automatico
Il server controlla ogni 5 minuti questo branch (`VERSION` nella cartella del pannello) e sostituisce **solo i file in `UPDATE_PATHS`**, poi si riavvia. Conseguenze:
1. Ogni modifica a `server.py` pushata qui arriva da sola sul PC di Gianluca quando `VERSION` sale. Va quindi fatta con cura e concordata con la conversazione "stream deck", che la sta modificando.
2. Un file nuovo (`stato.py`) non viene scaricato se non è in `UPDATE_PATHS`. Per questo la proposta lo aggiunge, e importa il modulo in `try/except`: se manca, il pannello funziona lo stesso e `/stato` risponde 503.

## Proposta (poi applicata come descritto sopra)
Originariamente in `note/proposta-stato/`:
- `stato.py`: funzione pura `calcola_stato(STATE, CLAUDE, adesso)` → `{"v":1,"stato":...,"attivita":...}`. Stati: `tocca_a_te` (se una scheda ha `needs`), `claude_lavora`, `claude_finito` (scheda in `done` non ancora guardata), `attivita` (con `montaggio` o `stampa3d`), `nessuna`. Dati di Claude ignorati se l'estensione tace da più di 30 secondi. Solo valori da un elenco fisso.
- `test_stato.py`: 17 casi, tutti passano (priorità, estensione muta, pagina sconosciuta, nessun testo "segreto" nella risposta).
- `server-stato.patch`: 4 modifiche a `server.py` (import protetto, `"stato.py"` in `UPDATE_PATHS`, route `GET /stato` con controllo token, route `POST /api/claude-code/state`). Si applica con `patch -p1` dalla cartella del pannello; provato su una copia con `PANEL_DEMO=1`: `/stato` risponde `nessuna`, dopo aver simulato una scheda in `needs` risponde `tocca_a_te`.

## Aggiunta: Claude Code da terminale, app desktop e VS Code
Risposta di Gianluca: usa Claude solo da Edge, ma il progetto deve funzionare anche per chi usa terminale e app. Preparato:
- `progetti/stream-friend/software/hook-claude-code/`: `claude_hook.py` (stdlib, non blocca mai Claude Code, invia solo id anonimo + stato), `settings-esempio.json` e una guida per chi costruisce.
- `stato.py` ora registra anche le sessioni degli hook (`registra_evento`, scadenze: working 15 min, needs 2 h, done 2 min) e le unisce alle schede di Edge; la patch aggiunge `POST /api/claude-code/state`. 17 casi di test.
- Provato end to end su copia del server in modalità demo, usando lo script vero: working → needs → (idle_prompt ignorato) → done → end, e server irraggiungibile = uscita 0 senza errori. Nessun testo del prompt compare nel registro del server.
- **Non provato** in una vera sessione di Claude Code (formato degli hook e valori di `notification_type` scritti secondo la documentazione che conosco): va verificato alla prima prova.

## Lato scheda (quando si integra)
`SERVER_URL` e `SERVER_TOKEN` sono già in `secrets.example.h`. La scheda farà `GET {SERVER_URL}/stato?t={SERVER_TOKEN}` ogni 3-5 secondi (risposta di poche decine di byte, `Connection: close`), con timeout corto: se il server non risponde, mostra ora e frasi.

## Domande aperte
- Che cosa intendevi con "MONTAGGIO": DaVinci (`resolve`)? E Bambu Studio come "stampa 3D"?
- Chi applica la patch e alza `VERSION`: la conversazione "stream deck" o io con il tuo ok?
