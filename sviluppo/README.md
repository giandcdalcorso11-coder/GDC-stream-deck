# Sviluppo: GDC desk accessorize

Area di lavoro: documenti di sessione, note, esperimenti. Ciò che serve a chi costruisce sta in `../progetti/`.
Un solo repo, pubblico: nei documenti di sessione c'è la storia dei progetti, e va bene che si legga.
Credenziali, token e password restano comunque fuori (file `secrets`/`.env` ignorati da git).

## Conversazioni

| Conversazione | Ruolo |
| --- | --- |
| GDC desk accessorize - gestione | Madre: indice e decisioni trasversali |
| stream deck | Progetto pannello iPad |
| stream friend | Progetto Compagno di giornata (schermetto ESP32-C6) |
| orologio clessidra | Progetto orologio da scrivania a clessidra (Arduino Nano) |

## Progetti

| Progetto | Sviluppo (qui) | Pubblico | Stato |
| --- | --- | --- | --- |
| stream deck | `stream-deck/` | `../progetti/stream-deck-ipad/` | In uso: pannello versione 37, pagine per programma, estensione di Edge, aggiornamento automatico |
| stream friend | `stream-friend/` | `../progetti/stream-friend/` | Step 1: sketch scritto, da provare |
| orologio clessidra | `orologio-clessidra/` | `../progetti/orologio-clessidra/` | v1 e v2: da documentare |

Ogni cartella di sviluppo ha `documento-sessione-<nome>.md` e `note/`.

## Decisioni trasversali

- Un solo server sul PC (`progetti/stream-deck-ipad/software/server.py`) serve tutti i dispositivi.
- Ogni step si chiude solo dopo una prova sul dispositivo vero.
- Ogni progetto tiene aggiornato il proprio documento di sessione.

## Nuovo progetto

1. Copia `progetti/_modello/` in `progetti/<nome>/` e crea `sviluppo/<nome>/` (documento di sessione + `note/`).
2. Aggiungi una riga qui e in `progetti/README.md`.
3. Apri una conversazione sotto la madre con lo stesso nome breve.
