# Scrivania: progetti

Indice di tutti i progetti per la scrivania. La conversazione madre si occupa di coordinarli;
ogni progetto ha la sua cartella e la sua conversazione.

| Progetto | Cartella | Stato | Documento |
| --- | --- | --- | --- |
| Pannello iPad (Stream Deck) | radice del repo (`server.py`, `web/`, `buttons.json`) | Step 2: verifica su Windows | `documento-sessione-gdc-stream-deck.md` |
| Compagno di giornata | `compagno-di-giornata/` | Step 1: da fare | `compagno-di-giornata/documento-sessione-compagno-di-giornata.md` |

## Decisioni trasversali

- Un solo server sul PC (`server.py`) serve tutti i dispositivi.
- Credenziali, token e password mai nel repo (file `secrets`/`.env` ignorati da git).
- Ogni step di ogni progetto si chiude solo dopo una prova sul dispositivo vero.
- Ogni progetto tiene il proprio documento di sessione aggiornato.

## Come aggiungere un progetto

1. Crea la cartella `nome-progetto/` con `README.md` e `documento-sessione-nome-progetto.md`.
2. Aggiungi una riga alla tabella sopra.
3. Apri una conversazione dedicata e indica quella madre come coordinamento.
