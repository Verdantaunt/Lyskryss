# Konfliktvakt

Egen hardware som ser på hva lysene faktisk gjør. To klynger som aldri får ha grønt samtidig gjør det likevel → hele krysset går til **gult blink** og **blir der til noen trykker reset**. **Arduinoen styrer den aldri.**

Krasjer koden, er `FASER` feil eller kortslutter en ledning, tar vakta det uansett. Ekte kryss har det samme og kaller det *conflict monitor*.

*Skjemaet under er generert med AI (Claude).*

![Konfliktvakt-kortet](bilder/konfliktvakt-kort.png)

## Flyten

```mermaid
flowchart TD
    G[Grønne signaler<br/>8 linjer] --> AND[AND per konfliktpar<br/>74HC08]
    AND --> OR[OR samler alt<br/>74HC32]
    OR --> F[RC-filter + Schmitt<br/>ca. 0,2 s, 74HC14]
    F --> R{{Selvholdende relé}}
    RS[Reset NC-knapp] -.bryter hold.-> R
    R --> K[Rødt og grønt av<br/>relé bryter jord]
    R --> B[Gult blink<br/>555 slipper reset]
```

## Hvorfor det er en ekte sikkerhetskrets

- 👀 **Måler på lampen**, ikke på koden. Ser feil uansett hvor de oppstår.
- 🔒 **Låser seg.** Forsvinner ikke selv om Arduinoen «retter opp».
- 🧹 **Tåler glipp.** Filteret ignorerer støy på mikrosekunder.

## Seks alarmer dekker alle 14 par

I stedet for én AND-port per konfliktpar (14 stykker) grupperes de:

| Alarm | Utløses når | Dekker parene |
| --- | --- | --- |
| K1 | G8 **og** (G1 eller G2 … G6) | 1-8 2-8 3-8 4-8 5-8 6-8 |
| K2 | G6 **og** (G1, G2, G4 eller G7) | 1-6 2-6 4-6 6-7 |
| K3 | G1 **og** G7 | 1-7 |
| K4 | G2 **og** G3 | 2-3 |
| K5 | G2 **og** G4 | 2-4 |
| K6 | G4 **og** G5 | 4-5 |

FEIL = K1 eller K2 eller … K6. Bygges med 3× 74HC32 (OR) og 2× 74HC08 (AND).

## De grønne signalene

Ta en avgrening fra samme 595-pinne som går til den grønne basemotstanden.

| Signal | Klynge | Fra |
| --- | --- | --- |
| G1 | 1 | #1 pinne 2 |
| G2 | 2 | #1 pinne 5 |
| G3 | 3 | #2 pinne 15 |
| G4 | 4 | #2 pinne 3 |
| G5 | 5 | #2 pinne 6 |
| G6 | 6 | #3 pinne 1 |
| G7 | 7 | #3 pinne 4 |
| G8 | 8 | #3 pinne 7 |

## Portene

74HC08 og 74HC32 har samme pinner: port 1 = inn 1, 2 ut 3 · port 2 = inn 4, 5 ut 6 · port 3 = inn 9, 10 ut 8 · port 4 = inn 12, 13 ut 11. Pinne 14 til 5 V, 7 til jord.

| Brikke | Port 1 | Port 2 | Port 3 | Port 4 |
| --- | --- | --- | --- | --- |
| OR-A (74HC32) | G1, G2 → a | G3, G4 → b | G5, G6 → c | a, b → d |
| OR-B (74HC32) | d, c → «1–6» | G4, G7 → f | a, f → «1,2,4,7» | K1, K2 → m |
| AND-A (74HC08) | G8, «1–6» → K1 | G6, «1,2,4,7» → K2 | G1, G7 → K3 | G2, G3 → K4 |
| AND-B (74HC08) | G2, G4 → K5 | G4, G5 → K6 | Ubrukt | Ubrukt |
| OR-C (74HC32) | K3, K4 → n | K5, K6 → o | m, n → p | p, o → **FEIL** |

Ubrukte innganger (AND-B pinne 9, 10, 12, 13) til jord. En flytende CMOS-inngang er en tilfeldighetsgenerator du ikke vil ha i en sikkerhetskrets.

**Test før alt er koblet:** bygg bare AND-A port 4 (G2 og G3 → K4) med en LED på utgangen. Sett klynge 2 og 3 i samme fase i koden: LED-en skal lyse.

## Filter, driver og releer

74HC14: pinne 14 til 5 V, 7 til jord.

| Fra | Til |
| --- | --- |
| FEIL | 100 kΩ → punkt X |
| Punkt X | 2,2 µF til jord, og 74HC14 pinne 1 |
| 74HC14 pinne 2 | 74HC14 pinne 3 |
| 74HC14 pinne 4 | 1 kΩ → basen på driver-2N2222 |
| Driver emitter | Jord |
| Driver kollektor | Begge relespolene, andre ende til 5 V |
| Over hver spole | 1N4007, stripe mot 5 V |
| Rele 1 COM | Driver kollektor |
| Rele 1 NO | Reset-knapp (NC) → jord |
| Rele 2 COM | Jord |
| Rele 2 NC | Emitterbussen (alle røde og grønne emittere) |
| Driver kollektor | 74HC14 pinne 5 |

Ubrukte 74HC14-innganger (pinne 9, 11, 13) til jord.

**Selvhold, forklart:** når driveren trekker releet, lukker rele 1 sin NO-kontakt. Den kobler driverens kollektor til jord via reset-knappen, altså parallelt med transistoren. Nå holder releet seg selv inne selv om FEIL forsvinner. Bare et trykk på reset (som åpner NC-knappen) bryter det.

Tinkercad har bare SPDT-relé, derfor to releer med spolene i parallell.

## Gult blink (555)

| 555-pinne | Til |
| --- | --- |
| 8 VCC | 5 V (alltid) |
| 1 GND | Jord |
| 4 reset | 74HC14 pinne 6 |
| 7 | 10 kΩ til 5 V, og 68 kΩ til pinne 6 |
| 6 og 2 | Koblet sammen, 10 µF til jord |
| 5 | 10 nF til jord |
| 3 ut | Én 1N4148 til hver av de 8 gule basenodene (stripe mot noden) |

Driverens kollektor er høy i normal drift og lav ved feil (holdt nede av rele 1). Inverteren snur det, så 555-ens reset er lav (av) i normal drift og høy (blinker) ved feil.

**Feilsignal til Arduinoen:** koble 74HC14 pinne 6 til **A3**. Høy = feil. `lyskryss.ino` skriver det i Serial Monitor. Lese, ikke styre.

## Test den med vilje

- [ ] Sett to konflikterende klynger i samme fase i `FASER`
- [ ] Sjekk at krysset går til gult blink
- [ ] Rett `FASER` igjen og sjekk at det *fortsatt* blinker
- [ ] Trykk reset og sjekk at normal drift kommer tilbake

(`verktoy/sjekk_faser.py` vil rope når du gjør steg 1. Det er meningen. Ignorer den akkurat denne gangen.)
