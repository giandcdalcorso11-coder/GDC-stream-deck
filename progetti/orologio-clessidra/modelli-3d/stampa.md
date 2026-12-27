# Stampa 3D

Una cartella per versione: `v1/` e `v2/` (i modelli sono diversi). In `stl/` ci sono i file pronti da importare nel tuo slicer; in `sorgenti/` i file originali (CAD e progetti di stampa).

Gli STL sono in millimetri e già nella posa di stampa: base con il piano appoggiato sul piatto, copertura con l'apertura rivolta verso l'alto.

## Impostazioni consigliate (usate per i modelli originali)

Stampante Bambu Lab A1, PLA, layer 0,2 mm, 3 pareti, riempimento 15%, supporti attivi. Ingombro: circa 110 × 195 mm in pianta.

| Parte | v1 | v2 |
| --- | --- | --- |
| Base (STL) | [base.stl](v1/stl/base.stl), altezza 41,4 mm | [base.stl](v2/stl/base.stl), altezza 44 mm |
| Copertura (STL) | [copertura.stl](v1/stl/copertura.stl), altezza 50 mm | [copertura.stl](v2/stl/copertura.stl), altezza 50 mm |

## Magneti e viti

Tutti i modelli hanno 14 fori da Ø 3,4 mm e profondi 1,2 mm sul bordo della base e 14 uguali sul bordo della copertura, per magneti a disco Ø 3 × 1 mm (28 in tutto). I perni dei moduli hanno fori pilota per viti piccole (v2: 14 fori da Ø 2,0 mm).

## v1

| File | Contenuto |
| --- | --- |
| [v1/sorgenti/base.step](v1/sorgenti/base.step) | Base (CAD Onshape, formato STEP) |
| [v1/sorgenti/copertura_0.2.3mf](v1/sorgenti/copertura_0.2.3mf) | Copertura, già impostata per la stampa (Bambu Studio) |
| [anteprima copertura](../immagini/v1-copertura-anteprima-slicer.png) | Anteprima dello slicer |

Forma a clessidra (otto) in pianta. I fori sul bordo esterno della base ospitano dei **magneti**: la copertura si chiude magneticamente.

## v2

| File | Contenuto |
| --- | --- |
| [v2/sorgenti/clessidra_stampa.3mf](v2/sorgenti/clessidra_stampa.3mf) | Progetto di stampa con due piastre: base e copertura |
| [anteprima base](../immagini/v2-base-anteprima-slicer.png) | Piastra 1: base con i distanziali per i moduli e la parte in alto a destra per la scheda dei pulsanti |
| [anteprima copertura](../immagini/v2-copertura-anteprima-slicer.png) | Piastra 2: copertura con le fessure |

Nella base c'è una parte in alto a destra su cui si avvita, con viti, una scheda millefori che porta i tre pulsanti.
