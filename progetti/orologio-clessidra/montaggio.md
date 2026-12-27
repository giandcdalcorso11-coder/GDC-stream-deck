# Montaggio

## v1: collegamenti

Cablaggio diretto sull'Arduino Nano Every, con i moduli appoggiati su distanziali stampati nella base (vedi `immagini/v1-interno-montaggio.jpg` e i video in `immagini/`) (schema: `hardware/schemi/v1-schema-elettrico.png`, il file sorgente KiCad non è ancora archiviato).

| Modulo | Pin del modulo | Pin Arduino Nano |
| --- | --- | --- |
| Matrice LED 1 (MAX7219) | DIN / CS / CLK | D8 / D9 / D10 |
| Matrice LED 2 (MAX7219) | DIN / CS / CLK | D4 / D5 / D6 |
| Display TM1637 | CLK / DIO | D2 / D3 |
| RTC DS3231 (I2C) | SDA / SCL | A4 / A5 |
| Potenziometro (cursore) | | A0 |

Il potenziometro è montato sul lato della base.

Tutti i moduli e il potenziometro vanno alimentati a **5V** e collegati a **GND**.

Note:
- Le due matrici sono montate con orientamento diverso: lo sketch ruota di 90° i frame della seconda (`showRotatedFrame`).
- Base e copertura si stampano in 3D (`modelli-3d/v1/`); la copertura si chiude con dei magneti inseriti nei fori sul bordo della base.

## v2

Da scrivere: PCB personalizzata, 3 pulsanti, nuovi modelli.
