# Montaggio

Prima di cominciare: stampa le parti ([Stampa 3D](modelli-3d/stampa.md)) e procurati i moduli ([Componenti](componenti.md)).
Il progetto ha due versioni; la v2 è consigliata. La v1 è descritta per completezza.

Parole usate qui: **base** = il piano su cui si fissano i moduli; **copertura** = il guscio che si chiude sopra.

---

## v2 (consigliata)

**Riconoscere i componenti** (foto della v2 montata, vista dall'alto, senza copertura):

![Componenti della v2 numerati](immagini/v2-componenti-numerati.jpg)

| N. | Componente |
| --- | --- |
| 1 | Matrice LED 8×8 con MAX7219 (quella in alto) |
| 2 | Modulo RTC DS3231, con la pila a bottone |
| 3 | Scheda millefori con i tre pulsanti (stelo lungo) |
| 4 | Matrice LED 8×8 con MAX7219 (quella in basso) |
| 5 | Potenziometro con manopola (luminosità) |
| 6 | PCB shield bianca con l'Arduino Nano Every innestato (connettore micro USB a destra) |
| 7 | Display a 4 cifre TM1637 |

**File che servono**

| Cosa | File |
| --- | --- |
| Base e copertura da stampare | [base.stl](modelli-3d/v2/stl/base.stl), [copertura.stl](modelli-3d/v2/stl/copertura.stl) (oppure il [3MF](modelli-3d/v2/sorgenti/clessidra_stampa.3mf)) |
| PCB (shield per Nano Every) | [schema, circuito e progetto KiCad](hardware/pcb/README.md) |
| Sketch da caricare | [software/v2](software/v2/README.md) |
| Come si usa | [funzionamento.md](funzionamento.md) |
| Foto del montaggio | [interno 1](immagini/v2-montaggio-interno-1.jpg), [interno 2](immagini/v2-montaggio-interno-2.jpg), [laterale](immagini/v2-montaggio-laterale.jpg), [variante con plexiglass](immagini/v2-interno-variante-plexiglass.jpg), [finito](immagini/v2-finito.jpg) |

**Passi**

1. **Stampa** base e copertura ([impostazioni](modelli-3d/stampa.md)).
2. **PCB:** fai realizzare la scheda con i [Gerber](hardware/pcb/shield_per_arduino_nano_every-gerber.zip) (vedi anche il [README della PCB](hardware/pcb/README.md)) e salda gli header femmina (4 × 1x15, 2 × 1x10, 2 × 1x04, 1 × 1x02, passo 2,54 mm). Innesta l'Arduino Nano Every sulla scheda. I pin 5V e GND sono ripetuti più volte: servono a collegare tutti i moduli senza saldare i cavi tra loro.
3. **Pulsanti** (n. 3 nella foto): su una scheda millefori monta i tre pulsanti (un capo di ognuno a GND, l'altro al pin: SU, GIÙ, MENU). Avvita la millefori, con viti piccole, nella parte in alto a destra della base: i pulsanti sporgono dal lato dell'orologio (vedi la [foto](immagini/v2-finito.jpg)). Il potenziometro, con la sua manopola, va nell'alloggiamento sul lato sinistro della base e la manopola esce dal lato dell'orologio.
4. **Magneti:** inserisci un magnete a disco Ø 3 × 1 mm in ognuno dei 14 fori della base e dei 14 della copertura (28 in tutto) e verifica che ogni coppia si attiri; poi **fissa i moduli** sui perni stampati della base (14 fori pilota da 2 mm): le due matrici LED, il display e l'RTC. Metti la PCB con il Nano sulla base.
5. **Collega** con cavetti dupont secondo la tabella qui sotto.
6. **Carica lo sketch** ([software/v2](software/v2/README.md)) dall'Arduino IDE, collegando il Nano al computer con un cavo micro USB.
7. **Prova** a copertura aperta: le matrici devono animarsi e il display mostrare l'ora. Imposta l'ora con i pulsanti ([funzionamento.md](funzionamento.md#v2)).
8. **Chiudi** con la copertura stampata (quella bianca dei modelli 3D).

**Variante facoltativa: copertura in plexiglass.** L'autore ha fatto un test con un pannello trasparente al posto della copertura stampata (vedi la [foto](immagini/v2-interno-variante-plexiglass.jpg)): il plexiglass va **sagomato** sulla forma a clessidra e **incollato sul profilo** (bordo) della scatola. Non è la soluzione di base e i modelli 3D di questo repository sono quelli con la copertura stampata, quindi è una modifica da fare con il proprio materiale.

**Collegamenti v2**

| Modulo | Pin del modulo | Pin Arduino Nano Every |
| --- | --- | --- |
| Matrice LED 1 (MAX7219) | DIN / CS / CLK | D8 / D9 / D10 |
| Matrice LED 2 (MAX7219) | DIN / CS / CLK | D4 / D5 / D6 |
| Display TM1637 | CLK / DIO | D2 / D3 |
| RTC DS3231 (I2C) | SDA / SCL | A4 / A5 |
| Potenziometro (cursore) | | A0 |
| Pulsante SU | altro capo a GND | D11 |
| Pulsante GIÙ | altro capo a GND | D7 |
| Pulsante MENU | altro capo a GND | A1 |

Tutti i moduli e il potenziometro si alimentano a **5V** e **GND** (dagli header ripetuti della PCB). I pulsanti usano la resistenza di pull-up interna dell'Arduino.
Il display è montato capovolto di 180°: lo sketch lo tiene in conto.

---

## v1

![Interno della v1](immagini/v1-interno-montaggio.jpg)

**File che servono**

| Cosa | File |
| --- | --- |
| Base e copertura da stampare | [base.stl](modelli-3d/v1/stl/base.stl), [copertura.stl](modelli-3d/v1/stl/copertura.stl) |
| Schema dei collegamenti | [v1-schema-elettrico.png](hardware/schemi/v1-schema-elettrico.png) |
| Sketch da caricare | [software/v1](software/v1/README.md) |
| Foto e video del montaggio | [v1-interno-montaggio.jpg](immagini/v1-interno-montaggio.jpg), [v1-finito.jpg](immagini/v1-finito.jpg), [video componenti](immagini/v1-componenti-sulla-base.mp4), [video cablaggio](immagini/v1-cablaggio-e-copertura.mp4) |

**Passi**

1. **Stampa** base e copertura.
2. **Magneti:** inserisci un magnete a disco Ø 3 × 1 mm in ognuno dei 14 fori della base e dei 14 della copertura (28 in tutto): servono a chiudere la copertura. Prima di incollarli verifica che ogni coppia si attiri.
3. **Fissa i moduli** sui distanziali stampati della base (vedi la [foto](immagini/v1-interno-montaggio.jpg)): matrici, display, RTC e Nano Every. Il potenziometro va sul lato della base.
4. **Collega** con cavi secondo lo schema e la tabella. Nella v1 non c'è PCB: per distribuire 5V e GND ai moduli i cavi vanno **saldati tra loro**.
5. **Carica lo sketch** ([software/v1](software/v1/README.md)). Attenzione al bug noto dell'ora ([funzionamento.md](funzionamento.md#il-bug-della-v1)).
6. **Chiudi** con la copertura.

**Collegamenti v1**

| Modulo | Pin del modulo | Pin Arduino Nano Every |
| --- | --- | --- |
| Matrice LED 1 (MAX7219) | DIN / CS / CLK | D8 / D9 / D10 |
| Matrice LED 2 (MAX7219) | DIN / CS / CLK | D4 / D5 / D6 |
| Display TM1637 | CLK / DIO | D2 / D3 |
| RTC DS3231 (I2C) | SDA / SCL | A4 / A5 |
| Potenziometro (cursore) | | A0 |

Le due matrici sono montate con orientamento diverso: lo sketch ruota di 90° i frame della seconda.
