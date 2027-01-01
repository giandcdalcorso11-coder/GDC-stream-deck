# Collegare Claude Code allo schermetto (terminale, app desktop, VS Code)

Lo schermetto mostra **TOCCA A TE** quando Claude aspetta una tua risposta o un permesso, e **CI STA LAVORANDO** mentre lavora.
Per Claude aperto in **Edge** basta l'estensione del pannello (`../../../stream-deck-ipad/software/edge-extension/`).
Per **Claude Code** da terminale, dall'app desktop o da VS Code si usano gli *hook*: piccoli comandi che Claude Code esegue a ogni evento.
I due modi convivono: lo schermo mostra lo stato più urgente tra tutti.

> Stato: pronto da provare. Serve il server del pannello con il supporto a `/stato` (vedi `sviluppo/stream-friend/note/proposta-stato/`, non ancora applicato).

## Cosa viene inviato (privacy)
Solo un **identificativo anonimo della sessione** (un'impronta, non il vero id) e una parola: `working`, `needs`, `done` o `end`.
Mai il testo dei prompt, le risposte, i nomi dei file o delle cartelle. Il server conserva le sessioni solo in memoria.
Lo schermetto, a sua volta, riceve soltanto la categoria (`tocca_a_te`, `claude_lavora`, ...).

## Installazione
1. Serve Python 3 (già richiesto dal pannello). Copia `claude_hook.py` in un posto fisso, ad esempio `C:\GDC\claude_hook.py` o `~/gdc/claude_hook.py`.
2. Se il server non gira sullo stesso computer di Claude Code, o ha un token (`settings.token` in `buttons.user.json`), crea `~/.gdc-panel.json`
   (su Windows `C:\Users\<tu>\.gdc-panel.json`):
   ```json
   {"url": "http://192.168.1.20:8080", "token": "il-tuo-token"}
   ```
   In alternativa usa le variabili d'ambiente `GDC_PANEL_URL` e `GDC_PANEL_TOKEN`. Senza niente, usa `http://localhost:8080` senza token.
3. Apri il file delle impostazioni di Claude Code: `~/.claude/settings.json` (Windows: `C:\Users\<tu>\.claude\settings.json`).
   È lo stesso file per terminale, app desktop ed estensione di VS Code. Aggiungi (o unisci) il blocco `hooks` di `settings-esempio.json`,
   sostituendo `/percorso/claude_hook.py` con il percorso vero. Su Windows usa `python` o `py` al posto di `python3` e le barre doppie nel percorso (`C:\\GDC\\claude_hook.py`).
4. Riavvia Claude Code (o apri `/hooks` per controllare che gli hook siano caricati).

| Evento di Claude Code | Stato inviato | Significato |
| --- | --- | --- |
| `UserPromptSubmit` | `working` | hai dato un compito |
| `PostToolUse` | `working` | dopo un permesso accordato, torna a lavorare |
| `Notification` | `needs` | chiede un permesso o una risposta (l'avviso "sono in attesa" dopo aver finito è ignorato) |
| `Stop` | `done` | ha finito (resta segnalato 2 minuti) |
| `SessionEnd` | `end` | sessione chiusa: sparisce |

## Provare senza Claude
Con il server acceso:
```bash
echo '{"session_id":"prova"}' | python3 claude_hook.py needs
curl http://localhost:8080/stato        # deve rispondere "tocca_a_te"
echo '{"session_id":"prova"}' | python3 claude_hook.py end
```

## Limiti
- Le sessioni **nel cloud** (claude.ai/code sul web) non possono raggiungere il tuo computer: per quelle serve l'estensione di Edge.
- La chat normale dell'app desktop (non Claude Code) non ha hook e non è leggibile: non viene segnalata.
- Se Claude Code viene chiuso di colpo, "sta lavorando" scade da solo dopo 15 minuti.
- Se il server è spento o irraggiungibile l'hook non fa nulla e non rallenta Claude Code (timeout 1,5 secondi).
