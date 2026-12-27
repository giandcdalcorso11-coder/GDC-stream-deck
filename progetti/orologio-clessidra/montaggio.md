# Montaggio

## v1: collegamenti

Cablaggio diretto sull'Arduino Nano Every, con i moduli appoggiati su distanziali stampati nella base (vedi `immagini/v1-interno-montaggio.jpg` e i video in `immagini/`) (schema dei collegamenti: `hardware/schemi/v1-schema-elettrico.png`, disegnato in KiCad solo per documentare i collegamenti: la v1 non ha PCB).

| Modulo | Pin del modulo | Pin Arduino Nano |
| --- | --- | --- |
| Matrice LED 1 (MAX7219) | DIN / CS / CLK | D8 / D9 / D10 |
| Matrice LED 2 (MAX7219) | DIN / CS / CLK | D4 / D5 / D6 |
| Display TM1637 | CLK / DIO | D2 / D3 |
| RTC DS3231 (I2C) | SDA / SCL | A4 / A5 |
| Potenziometro (cursore) | | A0 |

Il potenziometro è montato sul lato della base.

Tutti i moduli e il potenziometro vanno alimentati a **5V** e collegati a **GND**. Nella v1 non c'è PCB: i 5V e i GND per tutti i moduli sono stati ottenuti **saldando i cavi tra loro** (è proprio ciò che la PCB della v2 risolve).

Note:
- Le due matrici sono montate con orientamento diverso: lo sketch ruota di 90° i frame della seconda (`showRotatedFrame`).
- Base e copertura si stampano in 3D (`modelli-3d/v1/`); la copertura si chiude con dei magneti inseriti nei fori sul bordo della base.

## v2

Da scrivere: PCB personalizzata, 3 pulsanti, nuovi modelli.
