# stream friend (Compagno di giornata)

Schermetto da scrivania (Waveshare ESP32-C6-LCD-1.47) con frasi motivazionali e stato di Claude,
stampa 3D, calendario, ora. Autonomo, solo tipografia, orizzontale.

| Cartella / file | Contenuto |
| --- | --- |
| `documento-sessione-stream-friend.md` | Vision, architettura, pipeline a step, storico sessioni |
| `firmware/` | Sketch per la scheda (credenziali in `secrets.h`, non nel repo) |
| `design/` | Riferimenti grafici e palette |
| `../server.py` | Server condiviso con il pannello iPad: qui andrà l'endpoint `/stato` (Step 2) |

Prossimo passo: Step 1 (schermo e orario). Step 2 attende l'analisi di `server.py`, che ora è nel repo.
