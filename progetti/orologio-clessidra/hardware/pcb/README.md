# PCB v2: shield per Arduino Nano Every

Scheda a doppio strato (circa 60 × 40 mm, spessore 1,6 mm) progettata in KiCad 9. L'Arduino Nano Every si innesta sulla scheda, che porta fuori tutti i suoi pin su header femmina comodi e **ripete più volte 5V e GND** (e SDA/SCL, VIN), al posto dei fili saldati tra loro della v1.

| File | Contenuto |
| --- | --- |
| `shield_per_arduino_nano_every.kicad_sch` | Schema |
| `shield_per_arduino_nano_every.kicad_pcb` | Circuito stampato |
| `shield_per_arduino_nano_every.kicad_pro` | Progetto KiCad |

Aprire il file `.kicad_pro` con KiCad 9 o più recente. Header usati (passo 2,54 mm): 4 × 1x15, 2 × 1x10, 2 × 1x04, 1 × 1x02.

I file Gerber per l'ordine in fabbrica non sono ancora stati esportati (da fare da KiCad: File, Fabrication outputs, Gerbers).
