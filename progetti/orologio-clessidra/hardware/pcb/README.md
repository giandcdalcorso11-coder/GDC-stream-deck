# PCB v2: shield per Arduino Nano Every

Scheda a doppio strato (circa 60 × 40 mm, spessore 1,6 mm) progettata in KiCad 9. L'Arduino Nano Every si innesta sulla scheda, che porta fuori tutti i suoi pin su header femmina comodi e **ripete più volte 5V e GND** (e SDA/SCL, VIN), al posto dei fili saldati tra loro della v1.

| File | Contenuto |
| --- | --- |
| `shield_per_arduino_nano_every.kicad_sch` | Schema |
| `shield_per_arduino_nano_every.kicad_pcb` | Circuito stampato |
| `shield_per_arduino_nano_every.kicad_pro` | Progetto KiCad |

Aprire il file `.kicad_pro` con KiCad 9 o più recente. Header usati (passo 2,54 mm): 4 × 1x15, 2 × 1x10, 2 × 1x04, 1 × 1x02.

## File per la produzione (Gerber)

Per ordinare la scheda in una fabbrica di PCB carica lo zip [shield_per_arduino_nano_every-gerber.zip](shield_per_arduino_nano_every-gerber.zip) (gli stessi file, sciolti, sono in [gerber/](gerber/)). Contiene: rame fronte e retro (`.gtl`, `.gbl`), maschera (`.gts`, `.gbs`), serigrafia (`.gto`, `.gbo`), pasta (`.gtp`, `.gbp`), sagoma (`.gm1`) e forature (`PTH.drl`, `NPTH.drl`). Esportati con KiCad 9.0.9.

**Prima di ordinare, controlla in KiCad.** Il controllo automatico delle regole (DRC, [rapporto](gerber/drc-report.txt)) segnala:
- 2 sovrapposizioni degli ingombri (courtyard) tra il Nano e due header: sono solo avvisi di ingombro, normali per una scheda su cui il Nano si innesta;
- 2 collegamenti GND mancanti: il pin 4 (GND) del Nano e il pin 1 (GND) di un header da 1x10 risultano staccati dal resto della massa. Apri la scheda in KiCad, verifica le linee di collegamento mancanti (ratsnest) e, se servono, aggiungi le piste prima di ordinare.
I Gerber riflettono la scheda così com'è nel file.
