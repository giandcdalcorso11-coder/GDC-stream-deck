**Progetto: stream deck (pannello iPad).** Il codice e' in `software/`; questa guida vale da li'.

# Pannello per iPad (Spotify + orologio + volume + pulsanti)

Pagina web pensata per **iPad Air 1 / iOS 12** (JavaScript ES5, nessuna funzione moderna).
Un piccolo server sul PC Windows la serve all'iPad via Wi-Fi.

## Aggiornamento automatico
Dopo l'installazione di questa versione il pannello si aggiorna da solo: all'avvio e ogni 5 minuti il server controlla
su GitHub (file `VERSION`), scarica i file nuovi, li sostituisce e si riavvia (`start.bat` lo rilancia da solo).
Restano le tue impostazioni (porta, token, stile) e viene salvata una copia di `server.py` e `buttons.json` (`.bak`).
L'estensione di Edge si ricarica da sola quando cambia la sua versione. Sull'iPad basta riaprire il pannello da Safari.
Per disattivarlo metti `"autoUpdate": false` in `settings` di `buttons.json`.

## Installazione (consigliata: installatore guidato)
1. Copia la cartella `software/` sul PC (per esempio in `C:\GDC-stream-deck`) e fai doppio clic su **`installa.bat`**.
2. L'installatore controlla Python 3 (se manca propone di installarlo con winget), installa i componenti dell'icona vicino
   all'orologio, apre la porta 8080 del firewall solo sulle reti private (chiede conferma come amministratore), attiva l'avvio
   con Windows e fa partire il server.
3. Si apre da sola la guida con il codice QR: inquadralo con l'iPad e aggiungi il pannello alla Home.

## Installazione manuale / aggiornamento manuale
1. Sul PC installa **Python 3** da python.org (spunta "Add python.exe to PATH").
2. Copia questa cartella sul PC e fai doppio clic su `start.bat`.
   Per aggiornare a mano: chiudi la finestra del server, sostituisci i file della cartella con quelli nuovi
   (le tue personalizzazioni stanno in `buttons.user.json`, che non va sostituito) e rilancia `start.bat`.
3. Alla richiesta del firewall di Windows consenti l'accesso sulle **reti private**.
4. La finestra mostra l'indirizzo, es. `http://192.168.1.20:8080`. Aprilo in Safari sull'iPad (stessa Wi-Fi).
   Dopo un aggiornamento basta chiudere e riaprire il pannello sull'iPad.

## iPad
- Safari: Condividi -> *Aggiungi a Home*, cosi' si apre a schermo intero.
- Impostazioni -> Schermo e luminosita' -> **Blocco automatico: Mai**.
- Impostazioni -> Generali -> Accessibilita' -> **Accesso Guidato** (triplo clic su Home nel pannello).
- iOS non permette di aprire un'app in automatico all'accensione: dopo un riavvio tocca l'icona una volta.

## Come si usa
- **Due modalita' in orizzontale:** a riposo (pagina *Predefinito*) la parte con orologio, volume e comandi desktop
  occupa quasi tutto lo schermo e la pagina predefinita e' una striscia stretta a destra (icone per cambiare pagina
  e cinque pulsanti). Quando un programma con una pagina (Claude, DaVinci, Bambu...) e' in primo piano, la parte
  di sinistra si restringe e a destra compare la pagina del programma, con una breve animazione. In verticale resta
  il layout unico.
- **Orizzontale** (davanti alla tastiera) o **verticale** (a sinistra): la pagina si adatta da sola.
- **Stili:** tocca l'**orologio** per cambiare stile (Windows, Apple Glass, Neon, DJ). Lo stile resta salvato sull'iPad.
  Windows e DJ usano slider/fader, Apple e Neon usano manopole (si girano con un gesto circolare).
- **Luminosita':** tocca la scheda **CPU/RAM** per attenuare lo schermo (3 livelli).
- **Volume:** il controllo grande e' il volume di sistema, quelli piccoli sono Spotify, Chrome e Discord
  (si attivano quando l'app sta usando l'audio; altrimenti restano spenti). Si cambiano in `volumeApps`.
- **Comandi desktop** (sempre visibili): desktop precedente/successivo, panoramica, nuovo, chiudi desktop.
- **Pagine:** le schede cambiano pagina; la pagina cambia da sola in base al programma in primo piano
  (campo `match` di ogni pagina, es. `"resolve.exe"`).

## Pagina Claude (estensione di Edge)
La pagina Claude mostra i limiti di 5 ore e settimanali e, per ogni sessione di Claude Code aperta in Edge, il suo
contesto (rosso da 85%, arancione da 70%: e' il momento di fare un compact) e lo stato di ogni sessione (tre puntini = sta rispondendo, spunta verde = ha finito e non l'hai ancora vista, cerchio vuoto = ferma). Toccando una sessione Edge la porta
in primo piano. Serve l'estensione nella cartella `edge-extension` (istruzioni in `edge-extension/LEGGIMI.txt`):
si installa una sola volta e le autorizzazioni non vengono piu' richieste. Se la porta del server non e' 8080 o hai
messo un token, impostali dall'icona dell'estensione.

## Pulsanti personalizzabili
Modifica `buttons.json` (si ricarica da solo). Ogni pulsante: `id` unico, `label` (`<br>` per andare a capo),
`icon` (nome di un'icona in `web/index.html`), `cat` (`sys`, `audio`, `work`, `danger`: il colore dipende dallo stile),
`span` (larghezza in colonne), `small` e un'`action`:

| type | esempio |
|---|---|
| `hotkey` | `{ "type": "hotkey", "keys": "ctrl+shift+m" }` (lettere, cifre, f1-f24, ctrl, shift, alt, win, enter, esc, frecce, backslash...) |
| `media` | `{ "type": "media", "cmd": "playpause" }` |
| `url` | `{ "type": "url", "url": "https://..." }` (solo http/https) |
| `run` | `{ "type": "run", "path": "C:\\Programmi\\App\\app.exe", "args": [] }` |
| `saver` | `{ "type": "saver" }` avvia lo screen saver (deve essere impostato in Windows) |
| `lock` | `{ "type": "lock" }` blocca Windows |

L'iPad puo' eseguire solo i pulsanti scritti in questo file, mai comandi arbitrari.
Chiunque sia sulla tua Wi-Fi puo' pero' aprire la pagina: per proteggerla metti una parola in `"token"` dentro
`settings` e apri `http://IP:8080/?t=LA-TUA-PAROLA`.

## Limiti e cose da verificare
- I tasti delle pagine Claude, DaVinci e Bambu Studio sono **provvisori** (scorciatoie da verificare nei programmi).
- Il volume (sistema e per app) usa l'API audio di Windows via ctypes: **da provare sul PC**. Se non funziona il
  controllo resta spento e il server scrive il motivo nella finestra.
- Spotify: titolo e artista dal titolo della finestra (l'app deve essere aperta); niente copertina.

## Pagina Bambu Studio (trackpad)
Salva e Slice in alto, due trackpad (sinistro = muovere il modello, tasto sinistro del mouse; destro = muoversi nello spazio, tasto destro del mouse) e una ruota per lo zoom. Il puntatore del mouse deve stare sopra la vista 3D di Bambu Studio. La velocita' si regola con `padSpeed` in `settings` di `buttons.json` (default 2).

## Sequenze (pulsante "Aggiungi logo" di Bambu Studio)
Un pulsante con `"type": "sequence"` esegue dei passi in ordine: `click` (right/left), `menu` (voce di un menu a comparsa: per testo oppure per `index`, con `count` come controllo di sicurezza), `window` (attende una finestra col titolo), `key`, `text`, `wait`, `dump`. Per "Aggiungi logo" il mouse deve stare sopra il pezzo selezionato. Se qualcosa non va, la finestra nera del server scrive il motivo e l'elenco delle voci del menu.

## Avvio automatico con Windows e icona nella Home dell'iPad
- **PC:** doppio clic su `installa_avvio.bat` (una volta sola): il pannello parte da solo, senza finestra, quando accedi a Windows. `rimuovi_avvio.bat` lo toglie. Il registro del server senza finestra e' nel file `server.log`.
- **iPad:** in Safari apri l'indirizzo del pannello, tocca Condividi > "Aggiungi a Home". L'icona apre il pannello a schermo intero. Per ricaricare trascina verso il basso (dalla parte alta o da una zona libera); inoltre la pagina si ricarica da sola quando il server si aggiorna.


## Icona vicino all'orologio (Windows)

Con il server attivo compare un'icona nell'area di notifica (freccetta "icone nascoste" accanto all'orologio).
Tasto destro: Apri il pannello, Copia indirizzo (per darlo ad altri dispositivi), Mostra il registro,
Riavvia (all'avvio il server controlla gli aggiornamenti e li installa), Esci. Doppio clic: apre il pannello.
Al primo avvio il server installa da solo `pystray` e `Pillow`; se non ci riesce parte lo stesso, senza icona.


## Personalizzare pulsanti e pagine (senza perdere le modifiche negli aggiornamenti)

`buttons.json` contiene le pagine di fabbrica e viene sostituito a ogni aggiornamento: non modificarlo. Le tue scelte stanno in
`buttons.user.json` (creato da solo al primo avvio con le tue impostazioni: porta, token, stile, percorso del logo) e non viene mai toccato:

```json
{
  "settings": { "port": 8080, "token": "", "theme": "neon" },
  "hidePages": ["bambu"],
  "pages": [
    { "id": "resolve", "name": "DaVinci mio", "match": ["resolve.exe"], "buttons": [ ... ] },
    { "id": "mia", "name": "Mia pagina", "buttons": [ { "id": "x", "label": "Salva", "icon": "save", "action": { "type": "hotkey", "keys": "ctrl+s" } } ] }
  ]
}
```

- `settings`: sovrascrive le impostazioni di fabbrica.
- `pages`: una pagina con lo stesso `id` di una di fabbrica la sostituisce, le altre si aggiungono.
- `hidePages`: elenco di `id` di pagine da nascondere.
- `desktop` e `volumeApps`: se presenti sostituiscono quelli di fabbrica.
Ogni pulsante usa la stessa forma descritta sopra. Il file si ricarica da solo.


## Primo avvio: impostazione guidata

Al primo avvio il server apre sul PC la pagina `/setup.html` (si riapre dall'icona vicino all'orologio, voce "Impostazione guidata"):
un codice QR da inquadrare con l'iPad, i passi per aggiungere il pannello alla Home, l'interruttore per l'avvio con Windows,
il percorso dell'estensione di Edge e il collegamento alla cartella con `buttons.user.json`. Le azioni che cambiano il PC
(avvio con Windows, copia, apertura cartella) funzionano solo dal PC stesso, non dall'iPad. Il codice QR e' generato dal server
(`qr.py`, solo libreria standard).


## Editor dei pulsanti

Dal PC apri `http://localhost:8080/editor.html` (o dall'icona vicino all'orologio: "Editor dei pulsanti"). A sinistra le pagine
(nuova, nascondi, ripristina l'originale, elimina quelle tue), al centro i pulsanti (trascina per cambiare posizione, "Aggiungi
pulsante"), a destra nome, icona, colore e azione del pulsante scelto. Azioni: scorciatoia da tastiera, tasto multimediale,
indirizzo web, avvio di un programma, blocco di Windows. Le sequenze avanzate (menu, mouse, finestre) si conservano ma non si creano
dall'editor. "Salva" scrive in `buttons.user.json` (copia di sicurezza `.bak`): il pannello si aggiorna da solo e gli aggiornamenti
del programma non toccano le tue pagine. Salvare e' possibile solo dal PC, non dall'iPad.
In alto al centro c'e' l'anteprima vera del pannello (pagina selezionata, dati del PC, modifiche non ancora salvate), con i quattro stili e le due posizioni dell'iPad.
