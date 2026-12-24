# GDC desk accessorize: progetti

Indice di tutti i progetti per la scrivania. La conversazione madre ("GDC desk accessorize - gestione")
si occupa di coordinarli; ogni progetto ha la sua cartella e la sua conversazione annidata sotto di lei.

## Conversazioni

| Conversazione | Ruolo |
| --- | --- |
| GDC desk accessorize - gestione | Madre: indice, decisioni trasversali |
| stream deck | Progetto pannello iPad |
| stream friend | Progetto Compagno di giornata (schermetto ESP32-C6) |

| Progetto | Cartella | Stato | Documento |
| --- | --- | --- | --- |
| stream deck (pannello iPad) | radice del repo (`server.py`, `web/`, `buttons.json`) | Step 2: verifica su Windows | `documento-sessione-gdc-stream-deck.md` |
| stream friend (Compagno di giornata) | `stream-friend/` | Step 1: da fare | `stream-friend/documento-sessione-stream-friend.md` |

## Decisioni trasversali

- Un solo server sul PC (`server.py`) serve tutti i dispositivi.
- Credenziali, token e password mai nel repo (file `secrets`/`.env` ignorati da git).
- Ogni step di ogni progetto si chiude solo dopo una prova sul dispositivo vero.
- Ogni progetto tiene il proprio documento di sessione aggiornato.

## Come aggiungere un progetto

1. Crea la cartella `nome-progetto/` con `README.md` e `documento-sessione-nome-progetto.md`.
2. Aggiungi una riga alla tabella sopra.
3. Apri una conversazione dedicata e indica quella madre come coordinamento.

## Convenzioni di nome

- Conversazioni e cartelle usano lo stesso nome breve: `stream friend` -> `stream-friend/`.
- Documento di sessione di ogni progetto: `documento-sessione-<nome>.md` nella cartella del progetto
  (per `stream deck`, ancora alla radice: `documento-sessione-gdc-stream-deck.md`).
- Progetti futuri (es. orologio da scrivania): nome da decidere, poi cartella + riga nell'indice.
