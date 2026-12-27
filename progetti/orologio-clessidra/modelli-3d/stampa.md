# Stampa 3D

Una cartella per versione: `v1/` e `v2/` (i modelli sono diversi). Materiale, ugello, altezza layer, supporti e orientamento da indicare qui.

## v1

| File | Contenuto |
| --- | --- |
| `v1/sorgenti/base.step` | Base (CAD Onshape, formato STEP) |
| `v1/sorgenti/copertura_0.2.3mf` | Copertura, già impostata per la stampa (layer 0,2 mm, supporti attivi, Bambu Lab A1) |
| `immagini/v1-copertura-anteprima-slicer.png` | Anteprima dello slicer |

Forma a clessidra (otto) in pianta, circa 110 × 195 mm, 50 mm di altezza (copertura). I fori sul bordo esterno della base ospitano dei **magneti**: la copertura si chiude magneticamente.
Gli STL della v1 non sono ancora stati esportati (da fare dallo STEP/3MF).

## v2

| File | Contenuto |
| --- | --- |
| `v2/sorgenti/clessidra_stampa.3mf` | Progetto di stampa con due piastre: base e copertura |
| `immagini/v2-base-anteprima-slicer.png` | Piastra 1: base con i distanziali per i moduli e la parte in alto a destra per la scheda dei pulsanti |
| `immagini/v2-copertura-anteprima-slicer.png` | Piastra 2: copertura con le fessure |

Impostazioni nel 3MF: Bambu Lab A1, PLA, layer 0,2 mm, 3 pareti, riempimento 15%, supporti attivi, piatto Textured PEI. Dimensioni in pianta circa 110 × 195 mm; altezza base 44 mm, copertura 50 mm.

Nella base c'è una parte in alto a destra su cui si avvita, con viti, una scheda millefori che porta i tre pulsanti.
Gli STL non sono ancora esportati: il 3MF si stampa direttamente.
