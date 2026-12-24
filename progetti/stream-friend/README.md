# stream friend (Compagno di giornata)

Schermetto da scrivania (Waveshare ESP32-C6-LCD-1.47) con frasi motivazionali e stato di Claude,
stampa 3D, calendario e ora. Autonomo, solo tipografia, orizzontale.

**Stato:** in sviluppo, non ancora costruibile. **Difficoltà:** da definire. **Costo:** da definire.

| File / cartella | Contenuto |
| --- | --- |
| `componenti.md` | Lista componenti |
| `montaggio.md` | Montaggio e collegamenti |
| `funzionamento.md` | Come funziona, priorità degli stati, limiti |
| `software/` | Sketch per la scheda (credenziali in `secrets.h`, non nel repo) |
| `modelli-3d/` | Supporto a morsetto per lo stand del monitor (rimandato) |
| `immagini/` | Render e foto |
| `CHANGELOG.md` | Aggiornamenti |

Usa il server del pannello iPad: l'endpoint `/stato` andrà in `../stream-deck-ipad/software/server.py`.
