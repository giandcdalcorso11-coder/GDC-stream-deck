# Orologio da scrivania a clessidra (fai da te)

Un orologio da scrivania a forma di clessidra (un "8"): due matrici LED 8×8 fanno scendere la "sabbia" in un minuto, sotto un piccolo display mostra l'ora. Si costruisce con un Arduino Nano Every, parti stampate in 3D e pochi moduli economici.

![Orologio v2 finito](immagini/v2-finito.jpg)

## Quale versione costruire

| Versione | Cosa cambia | Stato |
| --- | --- | --- |
| **v2** | Ora impostabile con 3 pulsanti, PCB personalizzata (shield per Nano Every), modelli 3D nuovi | **consigliata**: costruita, provata e in uso |
| **v1** | Prima versione: cablaggio con fili saldati, ora impostata nello sketch | superata, con un bug noto (vedi [funzionamento](funzionamento.md#il-bug-della-v1)) |

**Stato:** v1 e v2 documentate; la v2 funziona ed è in uso. Restano da rigenerare i Gerber con la PCB corretta. **Difficoltà:** 3/5. **Tempo:** 3/5. **Costo (v2):** circa 60-80 € (stima, vedi [componenti](componenti.md)).

## Da dove cominciare

1. [Componenti](componenti.md): cosa serve.
2. [Stampa 3D](modelli-3d/stampa.md): base e copertura (STL pronti).
3. [Montaggio](montaggio.md): collegamenti e passi, con link ai file.
4. [Software](software/v2/README.md): sketch da caricare (v2).
5. [Funzionamento](funzionamento.md): come si usa e come si imposta l'ora.

## Tutti i file

| Cosa | v1 | v2 |
| --- | --- | --- |
| Sketch Arduino | [software/v1](software/v1/README.md) | [software/v2](software/v2/README.md) |
| Modelli 3D (STL) | [base](modelli-3d/v1/stl/base.stl), [copertura](modelli-3d/v1/stl/copertura.stl) | [base](modelli-3d/v2/stl/base.stl), [copertura](modelli-3d/v2/stl/copertura.stl) |
| Modelli 3D (sorgenti) | [base.step](modelli-3d/v1/sorgenti/base.step), [copertura 3MF](modelli-3d/v1/sorgenti/copertura_0.2.3mf) | [3MF base + copertura](modelli-3d/v2/sorgenti/clessidra_stampa.3mf) |
| Schema elettrico / PCB | [schema collegamenti](hardware/schemi/v1-schema-elettrico.png) (nessuna PCB) | [PCB KiCad e Gerber](hardware/pcb/README.md) |
| Foto e video | [v1-finito](immagini/v1-finito.jpg), [interno v1](immagini/v1-interno-montaggio.jpg), [video](immagini/) | [v2-finito](immagini/v2-finito.jpg), [interno v2](immagini/v2-montaggio-interno-1.jpg), [altre foto](immagini/) |

Altri documenti: [CHANGELOG](CHANGELOG.md).

## Foto della v2

| Interno, vista dall'alto | Variante con plexiglass (test) | Finito, in piedi | Finito, disteso |
| --- | --- | --- | --- |
| ![Interno della v2](immagini/v2-montaggio-interno-1.jpg) | ![Variante con plexiglass](immagini/v2-interno-variante-plexiglass.jpg) | ![v2 finito](immagini/v2-finito.jpg) | ![v2 finito, disteso](immagini/v2-finito-orizzontale.jpg) |

Nelle foto: la copertura stampata bianca (la luce dei LED si vede attraverso il fronte), la PCB bianca sotto il Nano Every, il potenziometro con la manopola sul lato, e i tre pulsanti su una millefori nel lobo in alto a destra, raggiungibili dal lato dell'orologio.

## Licenze

Codice: MIT ([LICENSE](../../LICENSE)). Modelli 3D, immagini e guide: CC BY-NC-SA 4.0 ([LICENSE-CONTENUTI.md](../../LICENSE-CONTENUTI.md)).

## Contatti

Domande, dubbi o foto della tua costruzione?
- Email: gdciateam@gmail.com. Rispondo io, personalmente: nessuna IA.
- Instagram: [@giandcdalcorso](https://www.instagram.com/giandcdalcorso/)
