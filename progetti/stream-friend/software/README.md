# Software: Waveshare ESP32-C6-LCD-1.47

Sketch Arduino in `stream_friend/` (Step 1: quattro schermate in orizzontale in base all'ora via Wi-Fi).

| File | Contenuto |
| --- | --- |
| `stream_friend/stream_friend.ino` | Sketch: Wi-Fi, ora NTP, disegno delle schermate, LED |
| `stream_friend/momento.h` | Dati dei quattro momenti e scelta in base all'ora (senza hardware) |
| `stream_friend/test_momento.cpp` | Prova sul PC della scelta del momento: `g++ test_momento.cpp -o tm && ./tm` |
| `stream_friend/font*.h`, `logo.h` | Font e logo bitmap generati (non modificare a mano) |
| `strumenti/genera_font.py`, `genera_logo.js` | Rigenerano font (Liberation Sans Bold / Serif Italic, licenza OFL) e logo dall'SVG in `immagini/` |
| `stream_friend/secrets.example.h` | Modello delle credenziali |

## Uso

1. Copia `stream_friend/secrets.example.h` in `stream_friend/secrets.h` (ignorato da git) e inserisci Wi-Fi 2,4 GHz.
2. Arduino IDE: core **esp32 by Espressif** (3.x), scheda "ESP32C6 Dev Module", **USB CDC On Boot: Enabled**.
3. Libreria: **GFX Library for Arduino** (moononournation).
4. Carica lo sketch. Orari: 07:00 Risveglio, 10:30 Allenamento, 19:00 Sera, 23:00 Notte; ogni momento dura fino al successivo.

Stile: palette e tipografia del brand book GDC (mockup C in `immagini/mockup-schermate.html`). All'accensione compare il logo per 2 secondi. I caratteri accentati nelle frasi sono supportati (Latin-1).

Display 172×320 ST7789 usato a 320×172. Pin e scostamento (34 px) presi dallo schema Waveshare: da confermare sulla scheda.

## Aggiornamento via Wi-Fi (OTA)

Il **primo** caricamento con OTA va fatto via USB. Dopo, la scheda si aggiorna da sola in rete.

1. In `secrets.h` imposta `OTA_PASSWORD` (e se vuoi `OTA_HOSTNAME`).
2. Arduino IDE → Strumenti → **Partition Scheme**: scegli uno schema con due slot app (es. "Default 4MB with spiffs"), non "Huge APP" o "No OTA". Carica via USB.
3. Quando la scheda è sul Wi-Fi, in Strumenti → **Porta** compare `stream-friend at <IP>` (porte di rete). Selezionala e carica come al solito; l'IDE chiede la password.
4. Durante l'aggiornamento lo schermo mostra una barra di avanzamento; a fine caricamento la scheda si riavvia.

Se la porta di rete non compare: PC e scheda devono essere sulla stessa rete (no rete ospiti), e il firewall di Windows deve consentire l'Arduino IDE (mDNS, UDP 5353) e la porta 3232. Alternativa dal terminale con arduino-cli: `arduino-cli upload -p <IP> --protocol network --upload-field password=<password> ...`.
Se un caricamento OTA va storto, resta sempre la via USB.
