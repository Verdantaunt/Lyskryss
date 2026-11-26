# Lyskryss

Behovsstyrt lyskryss med Arduino Uno: 8 klynger (signalgrupper), 24 lys via tre 74HC595-skiftregistre, én sensor per klynge, og en uavhengig konfliktvakt i hardware. Klyngen som har ventet lengst får grønt neste. Bygges og testes først i Tinkercad.

## Filer

| Mappe | Innhold |
| --- | --- |
| `lyskryss/` | Hele krysset |
| `test_skiftregister/` | Testkode som tenner én og én av de 24 lampene |

Tinkercad har ingen filimport: lim inn innholdet i `.ino`-fila i kodevinduet.

## Slik tenker krysset

- **Klynge:** lamper som alltid viser det samme (koblet i parallell på samme transistor).
- **Fase:** klynger som kan ha grønt samtidig uten å krysse hverandre. Defineres i `FASER` i `lyskryss.ino`.
- **Lysrekke (norsk):** rødt → rød+gul (1,5 s) → grønt → gult (3 s) → alt rødt (2 s).
- **Minimum / maks grønn:** 6 s / 20 s. Står det bil hos den som har grønt, holdes grønt til maks.
- **Lengst ventet:** sensor setter et venteflagg og starter en klokke. Fasen med den eldste ventende klyngen vinner.
- **Ingen venter:** grønt blir stående.
- Ingen `delay()` i krysset, alt går på `millis()`.

## Pinner (Arduino Uno)

| Pinne | Bruk |
| --- | --- |
| D8 | Data → 74HC595 #1 pinne 14 |
| D9 | Klokke → pinne 11 på alle tre |
| D10 | Latch → pinne 12 på alle tre |
| D2–D7, A0, A1 | Sensor klynge 1–8 (knapp til jord, `INPUT_PULLUP`) |
| D12 | Utrykningssignal, rød LED (blinker 60 s) |
| A2 | Utrykningsknapp (knapp til jord, `INPUT_PULLUP`) |
| D11, D13, A3–A5 | Ledig (fotgjengere, lese feilsignal fra konfliktvakta) |

## 74HC595-kobling

| Pinne | Til |
| --- | --- |
| 16 VCC, 10 MR | 5 V |
| 8 GND, 13 OE | Jord |
| 14 data | #1: Arduino D8. #2/#3: pinne 9 (Q7') på forrige brikke |
| 15, 1–7 (Q0–Q7) | Basemotstand 1 kΩ → NPN-transistor → lampe |

Rekkefølge: klynge 1 rød/gul/grønn på #1 Q0–Q2, klynge 2 på Q3–Q5 osv. I koden: rød = bit 3k, gul = 3k+1, grønn = 3k+2. Første byte som sendes havner i brikke #3.

## Konfliktvakt (hardware, ikke Arduino)

Oppdager to konflikterende grønne og låser krysset i gult blink til reset.

1. Les de 8 grønne signalene (enklest fra 595-utgangene, mer ekte fra transistorkollektorene via 74HC14).
2. Én AND-port (74HC08) per konfliktpar.
3. OR-porter (74HC32) samler alle AND-utgangene.
4. RC-filter (100 kΩ + 2,2 µF, ca. 0,2 s) + 74HC14 Schmitt: ignorerer støypip.
5. Driver en 2N2222 som trekker to 5 V-releer. NO-kontakt på rele 1 i serie med reset-knapp (NC) i parallell med transistoren = selvhold. Frihjulsdiode 1N4007 over hver spole.
6. Emitterne på alle røde og grønne transistorer går til jord via NC-kontakten på rele 2: feil = rødt og grønt av.
7. NE555 (10 kΩ, 68 kΩ, 10 µF, ca. 1 Hz) får strøm via NO-kontakten på rele 2 og blinker alle gule via diode-OR (1N4148) på basene til de gule transistorene.

Arduinoen kan lese feilsignalet, men skal aldri styre vakta. Med 8 klynger blir det mange konfliktpar: start med ett par og utvid.

## Status

- [x] Ett lys med transistorer
- [ ] Bestemme de 8 klyngene og konfliktmatrisen
- [ ] Fylle inn `FASER`
- [ ] Skiftregistre + 24 lys i Tinkercad
- [ ] 8 sensorer
- [ ] Hele krysset testet
- [ ] Konfliktvakt, ett par → alle par
- [ ] Fysisk bygg
