# Funzionamento

Priorità di cosa mostra lo schermo (1 = più alta):

1. Claude aspetta una risposta o un permesso (TOCCA A TE, LED lampeggiante)
2. Impegno imminente (calendario)
3. Stampa in corso (percentuale e tempo residuo)
4. Attività al PC
5. Frase del momento (funziona anche a PC spento)

La scheda interroga `/stato` sul server ogni pochi secondi. Alla scheda arriva solo la categoria,
mai titoli di finestre, nomi di file o contenuti. Dettagli e storia: `sviluppo/stream-friend/`.

## Da dove arrivano gli stati di Claude
- **Edge:** l'estensione del pannello legge le schede di claude.ai (anche Claude Code sul web).
- **Terminale, app desktop, VS Code:** gli hook di Claude Code, vedi `software/hook-claude-code/`.
