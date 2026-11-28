# Innkjøpsliste

Alt som trengs til krysset og konfliktvakta. «Reserve» er hvor mange ekstra som er lurt å ha når du brenner noe (du kommer til å brenne noe). Levende versjon med status ligger i Notion.

## Krysset

| Del | Antall | Reserve | Til |
| --- | --- | --- | --- |
| Arduino Uno | 1 | 0 | Styringen |
| 74HC595 skiftregister | 3 | 1 | 24 lysutganger |
| 16-pinners IC-sokkel | 3 | 0 | Slipper å lodde direkte på brikkene |
| NPN-transistor 2N2222 / BC547 | 24 | 6 | Én per lysutgang |
| Motstand 1 kΩ | 24 | 6 | Basemotstand per transistor |
| Motstand 220–330 Ω | 24 | 6 | Strømbegrensning, én per LED |
| LED rød | 8 | 4 | Én per klynge |
| LED gul | 8 | 4 | Én per klynge |
| LED grønn | 8 | 4 | Én per klynge |
| Trykknapp | 8 | 2 | Bil-sensorer, én per klynge |
| Regnbue-flatkabel 26–28 AWG ❓ | 1 | 0 | Fra kortet opp i mastene, 4 ledere per lampe (3 farger + felles). 3–5 m er en gjetning |

## Konfliktvakt

| Del | Antall | Reserve | Til |
| --- | --- | --- | --- |
| 74HC32 (4× OR) | 3 | 1 | To OR-trær og samling av 6 alarmer |
| 74HC08 (4× AND) | 2 | 1 | 6 AND: K1–K6 |
| 74HC14 (6× Schmitt-inverter) | 1 | 1 | Rent signal etter RC-filter, styrer 555-reset |
| NE555 | 1 | 1 | Gult blink |
| IC-sokkel 14-pinners DIP | 6 | 1 | 3× 74HC32, 2× 74HC08, 1× 74HC14 |
| IC-sokkel 8-pinners DIP | 1 | 1 | NE555 |
| Relé 5 V SPDT | 2 | 0 | Rele 1 selvhold, rele 2 kutter emitterbussen |
| Transistor 2N2222 | 1 | 1 | Driver relespolene |
| Diode 1N4007 | 2 | 2 | Frihjulsdiode over hver relespole |
| Diode 1N4148 | 16 | 4 | Diode-OR på basene til de 8 gule transistorene |
| Trykknapp NC (normalt lukket) | 1 | 0 | Reset |
| Motstand 100 kΩ | 1 | 1 | RC-filter, ca. 0,2 s |
| Kondensator 2,2 µF keramisk «225» | 1 | 1 | RC-filter. Ingen polaritet |
| Motstand 10 kΩ | 1 | 1 | 555 (pinne 7 til 5 V) |
| Motstand 68 kΩ (blå-grå-svart-rød-brun) | 1 | 1 | 555 (pinne 7 til 6/2). Ikke forveksle med 6,8 kΩ |
| Kondensator 10 µF elektrolytt | 1 | 1 | 555 timing. **Har polaritet**, minus mot jord |
| Kondensator 10 nF keramisk «103» | 1 | 1 | 555 pinne 5. Ikke forveksle med «104» (100 nF) |

## Felles

| Del | Antall | Reserve | Til |
| --- | --- | --- | --- |
| Kondensator 100 nF «104» | 6 | 4 | Avkobling ved hver IC |
| Kondensator 470 µF elektrolytt, min. 16 V | 1 | 1 | Over 5 V og jord, tar toppene når releene slår. **Har polaritet** |
| Strømforsyning 5 V 2 A | 1 | 0 | Lys og releer (Arduino kan gå på USB) |
| Koblingsbrett / veroboard + ledninger | 1 | 0 | Oppkobling |

❓ = ikke bestemt ennå, sjekk før kjøp.

> 💥 Elektrolyttkondensatorer har pluss og minus. Snur du en 470 µF på en 2 A forsyning, får du et lite nyttårsfyrverkeri i november.
