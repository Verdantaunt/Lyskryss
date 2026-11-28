# Klynger, konflikter og faser

Hvordan krysset er delt opp, og hvorfor ingen biler (i teorien) krasjer.

*Skjemaet under er generert med AI (Claude).*

![Plata sett ovenfra](bilder/plata.png)

## Ordliste

| Ord | Betyr |
| --- | --- |
| **Klynge** | En signalgruppe: lamper som alltid viser det samme. Koblet i parallell på samme transistor. |
| **Konfliktpar** | To klynger som krysser hverandre. De får **aldri** ha grønt samtidig. |
| **Fase** | En gjeng klynger som kan ha grønt samtidig fordi ingen av dem er et konfliktpar. |
| **Bitmaske** | Et tall der hver bit er av/på for én klynge. `0b00001101` = klynge 1, 3 og 4 (bit 0 = klynge 1, les fra høyre). |

## De 8 klyngene

| # | Fra | Bevegelse |
| --- | --- | --- |
| 1 | Nord | Rett fram |
| 2 | Nord | Venstre mot øst |
| 3 | Sør | Høyre mot øst |
| 4 | Sør | Rett fram |
| 5 | Øst | Høyre mot nord |
| 6 | Øst | Venstre mot sør |
| 7 | Vest | Høyre mot sør |
| 8 | Vest | Rett fram + venstre mot nord |

Ingenting går mot vest: bussen som svinger dit er bevisst utelatt. Fotgjengere er ikke med ennå (det krever en fjerde 74HC595).

## Konfliktmatrisen

`X` = konflikt. Matrisen er speilet, så 1-6 og 6-1 er samme par.

|   | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| - | - | - | - | - | - | - | - | - |
| **1** | · |   |   |   |   | X | X | X |
| **2** |   | · | X | X |   | X |   | X |
| **3** |   | X | · |   |   |   |   | X |
| **4** |   | X |   | · | X | X |   | X |
| **5** |   |   |   | X | · |   |   | X |
| **6** | X | X |   | X |   | · | X | X |
| **7** | X |   |   |   |   | X | · |   |
| **8** | X | X | X | X | X | X |   | · |

14 par: `1-6 1-7 1-8 2-3 2-4 2-6 2-8 3-8 4-5 4-6 4-8 5-8 6-7 6-8`

Klynge 8 (vest, rett fram + venstre) er krysset sin store drittsekk: den krasjer med alle unntatt 7.

## De 6 fasene

| Fase | Klynger | Hva skjer | `FASER[]` |
| --- | --- | --- | --- |
| 0 | 1 + 3 + 4 | Nord/sør rett fram, sør høyre | `0b00001101` |
| 1 | 1 + 2 + 5 | Alt fra nord, øst høyre | `0b00010011` |
| 2 | 3 + 5 + 6 | Alt fra øst, sør høyre | `0b00110100` |
| 3 | 7 + 8 | Alt fra vest | `0b11000000` |
| 4 | 3 + 4 + 7 | Alt fra sør, vest høyre | `0b01001100` |
| 5 | 2 + 5 + 7 | Nord venstre, øst og vest høyre | `0b01010010` |

Hver klynge er med i minst én fase, ellers ville den aldri fått grønt.

## Sjekk det automatisk

Endrer du `FASER` eller konfliktlista i `lyskryss.ino`, kjør:

```
python3 verktoy/sjekk_faser.py
```

Den leser begge deler rett fra koden og roper hvis to konflikterende klynger havner i samme fase, eller hvis en klynge ikke er med noe sted. Samme sjekk kjører på GitHub ved hver push (fanen **Actions**), så du får rødt kryss på commiten hvis du har tabbet deg ut.

## Slik velges neste fase

1. Hver sensor setter et **venteflagg** og noterer **når** bilen kom (hvis klyngen ikke allerede har grønt).
2. Klyngen som har ventet **lengst** bestemmer.
3. Blant fasene den klyngen er med i, velges den som gir grønt til **flest** ventende.
4. Ingen venter? Da blir grønt stående. Ingen vits å skifte for spøkelser.

Klynger som er med i både gammel og ny fase beholder grønt gjennom hele skiftet.

## Lysrekke og tider

```mermaid
stateDiagram-v2
    direction LR
    [*] --> ALTROD: oppstart
    GRONN --> GUL: noen venter (se under)
    GUL --> ALTROD: 3 s
    ALTROD --> RODGUL: 2 s
    RODGUL --> GRONN: 1,5 s
```

Grønt slippes når noen venter, minst 6 s har gått, **og** enten ingen bil står i aktiv fase eller 20 s har gått.

| Tid | Verdi |
| --- | --- |
| Min. grønn | 6 s |
| Maks grønn | 20 s (hvis andre venter) |
| Gul | 3 s |
| Alt rødt | 2 s |
| Rød + gul | 1,5 s |

Alt går på `millis()`, ingen `delay()`, så Arduinoen leser sensorene hele tida.
