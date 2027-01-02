# Changelog

## v43
- Editor: anteprima vera del pannello (modalita' `?preview=1` di `index.html`), con scelta dello stile e della posizione; mostra anche le modifiche non salvate.

## v43
- Endpoint `/stato` per lo schermetto stream friend (solo una categoria, mai contenuti) e `POST /api/claude-code/state` per gli hook di Claude Code da terminale, app desktop e VS Code. Non cambia nulla per il pannello.

## v42
- Editor dei pulsanti (`/editor.html`): pagine, pulsanti, icone, azioni; salva in `buttons.user.json`; voce nel menu dell'icona e nella guida di primo avvio.

## v41
- `installa.bat`: installatore guidato (Python, componenti dell'icona, firewall sulle reti private, avvio con Windows, prima partenza con la guida).

## v40
- Pagina di primo avvio `/setup.html` con codice QR, passi per la Home, avvio con Windows, estensione di Edge; voce nel menu dell'icona.

## v39
- Impostazioni e modifiche dell'utente in `buttons.user.json`: gli aggiornamenti sostituiscono solo `buttons.json` (pagine di fabbrica). Migrazione automatica delle impostazioni esistenti.

## v37
- Aggiornamento automatico dalla cartella `software/` del ramo condiviso; percorso del logo di Bambu in `settings.logoPath`.

## v1-v36
- Pagine per programma (Claude, DaVinci con ghiere, Bambu Studio), quattro stili, volume per app, estensione di Edge, aggiornamento automatico, icona nell'area di notifica. Storia completa: `sviluppo/stream-deck/documento-sessione-stream-deck.md`.

## v0.1
- Prima versione: orologio, Spotify, pulsanti personalizzabili. Parti Windows ancora da verificare su PC vero.
