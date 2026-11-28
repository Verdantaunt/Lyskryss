# Koblingsguide

Hver ledning i hele krysset, i den rekkefølgen du bør koble dem. **Test etter hvert steg.** Kobler du alt før du tester, har du 150 ledninger og null anelse om hvilken som er feil.

Det fulle koblingsnettet (plata, hovedkortet, vakt-kortet og pluggene) ligger i [`koblingsnett.html`](koblingsnett.html). Last ned og åpne i nettleseren, GitHub viser ikke HTML.

*Skjemaet under er generert med AI (Claude).*

![Hovedkortet](bilder/hovedkort.png)

## Oversikt

```mermaid
flowchart LR
    USB["USB 5 V"] --> ARD["Arduino Uno"]
    SEN["8 sensorer"] -->|"D2–D7, A0, A1"| ARD
    ARD -->|"D8, D9, D10"| SR["3x 74HC595"]
    SR -->|"24 utganger"| TR["24 transistorer"]
    TR --> LED["24 LED"]
    SR -->|"8 grønne"| KV["Konfliktvakt<br/>3x 74HC32, 2x 74HC08"]
    KV --> FI["RC-filter + 74HC14"]
    FI --> DR["Driver 2N2222"]
    DR --> RE["Rele 1 selvhold<br/>Rele 2 emitterbuss"]
    RE -->|"kutter jord rød/grønn"| TR
    DR -->|"via 74HC14"| T5["555 gult blink"]
    T5 -->|"8 dioder"| TR
```

## Byggerekkefølge

- [ ] **Steg 1:** Strøm og jord på koblingsbrettet
- [ ] **Steg 2:** Tre 74HC595 → test med `test_skiftregister.ino` og én LED rett på en utgang
- [ ] **Steg 3:** Én hel lyskanal med transistor → test
- [ ] **Steg 4:** Alle 24 kanaler, én brikke om gangen → test med `test_skiftregister.ino`
- [ ] **Steg 5:** 8 sensorer → last inn `lyskryss.ino` og test
- [ ] **Steg 6:** Konfliktvakt-logikken, ett par først
- [ ] **Steg 7:** Filter, driver og releer
- [ ] **Steg 8:** 555 og gult blink
- [ ] **Steg 9:** Test vakta med vilje

## 1. Strøm og jord

- Arduino **5V** → pluss-skinna, Arduino **GND** → minus-skinna. Alt i krysset deler samme jord.
- Hver IC får en **100 nF** fra VCC til GND, så tett på brikken som mulig.
- **470 µF** elektrolytt over 5 V og jord på skinna (minus-stripa mot jord).
- I Tinkercad holder Arduinoens 5 V. Fysisk: lys og releer på en ekstern 5 V 2 A, Arduino på USB, og jordene koblet sammen.

> ⚠️ Koble aldri ekstern 5 V inn på Arduinoens 5V-pinne mens USB står i. Felles **jord**, ikke felles pluss.

## 2. Arduino til skiftregistrene

Samme for alle tre brikkene:

| 74HC595-pinne | Til |
| --- | --- |
| 16 VCC | 5 V |
| 8 GND | Jord |
| 10 MR | 5 V |
| 13 OE | Jord |
| 11 klokke | Arduino D9 (alle tre) |
| 12 latch | Arduino D10 (alle tre) |

Kjeden:

| Fra | Til |
| --- | --- |
| Arduino D8 | #1 pinne 14 (data) |
| #1 pinne 9 (Q7') | #2 pinne 14 |
| #2 pinne 9 (Q7') | #3 pinne 14 |
| #3 pinne 9 | Ingenting |

**Test:** én LED med 220 Ω rett fra #1 pinne 15 til jord, kjør `test_skiftregister.ino`. Den skal blinke når Serial Monitor sier «Klynge 1 rod».

## 3. Lyskanalene

Samme kobling 24 ganger:

```mermaid
flowchart LR
    Q["595-utgang"] --> RB["1 kΩ"] --> B["Base"]
    V["5 V"] --> RL["220 Ω"] --> A["LED anode"]
    A --> K["LED katode"] --> C["Kollektor"]
    E["Emitter"] --> J["Jord eller emitterbuss"]
```

- **Felles anode (bestemt):** alle lampene i en mast deler én +5 V-ledning, og transistoren trekker katoden til hver lampe ned. Derfor 4 ledere per mast: +5 V, R, Gu, Gr. På det ferdige kortet sitter 220 Ω mellom kollektoren og pluggen i stedet for på anodesiden. Samme strøm, bare flyttet.
- **Røde og grønne:** emitteren går til **emitterbussen**, en egen skinne. I steg 1–5 kobler du bussen rett til jord. I steg 7 går den til jord via rele 2.
- **Gule:** emitteren rett til jord. Mellom 595-utgangen og basemotstanden sitter en **1N4148** (stripe mot motstanden), så 555-en kan mate samme punkt senere.
- Flere lamper i samme klynge: parallellkoble LED + 220 Ω mellom 5 V og samme kollektor.

> 📌 **Sjekk benrekkefølgen på transistoren.** 2N2222 og BC547 har ikke samme rekkefølge på E, B og C. I Tinkercad: hold musa over et ben for å se navnet. Fysisk: sjekk databladet.

### Alle 24 utgangene

| Bit | Brikke | Utgang | Pinne | Klynge | Farge | Emitter til |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | #1 | Q0 | 15 | 1 | 🔴 Rød | Buss |
| 1 | #1 | Q1 | 1 | 1 | 🟡 Gul | Jord |
| 2 | #1 | Q2 | 2 | 1 | 🟢 Grønn | Buss |
| 3 | #1 | Q3 | 3 | 2 | 🔴 Rød | Buss |
| 4 | #1 | Q4 | 4 | 2 | 🟡 Gul | Jord |
| 5 | #1 | Q5 | 5 | 2 | 🟢 Grønn | Buss |
| 6 | #1 | Q6 | 6 | 3 | 🔴 Rød | Buss |
| 7 | #1 | Q7 | 7 | 3 | 🟡 Gul | Jord |
| 8 | #2 | Q0 | 15 | 3 | 🟢 Grønn | Buss |
| 9 | #2 | Q1 | 1 | 4 | 🔴 Rød | Buss |
| 10 | #2 | Q2 | 2 | 4 | 🟡 Gul | Jord |
| 11 | #2 | Q3 | 3 | 4 | 🟢 Grønn | Buss |
| 12 | #2 | Q4 | 4 | 5 | 🔴 Rød | Buss |
| 13 | #2 | Q5 | 5 | 5 | 🟡 Gul | Jord |
| 14 | #2 | Q6 | 6 | 5 | 🟢 Grønn | Buss |
| 15 | #2 | Q7 | 7 | 6 | 🔴 Rød | Buss |
| 16 | #3 | Q0 | 15 | 6 | 🟡 Gul | Jord |
| 17 | #3 | Q1 | 1 | 6 | 🟢 Grønn | Buss |
| 18 | #3 | Q2 | 2 | 7 | 🔴 Rød | Buss |
| 19 | #3 | Q3 | 3 | 7 | 🟡 Gul | Jord |
| 20 | #3 | Q4 | 4 | 7 | 🟢 Grønn | Buss |
| 21 | #3 | Q5 | 5 | 8 | 🔴 Rød | Buss |
| 22 | #3 | Q6 | 6 | 8 | 🟡 Gul | Jord |
| 23 | #3 | Q7 | 7 | 8 | 🟢 Grønn | Buss |

**Test:** `test_skiftregister.ino` tenner én og én i akkurat denne rekkefølgen.

## 4. Sensorer

| Klynge | Arduino-pinne |
| --- | --- |
| 1 | D2 |
| 2 | D3 |
| 3 | D4 |
| 4 | D5 |
| 5 | D6 |
| 6 | D7 |
| 7 | A0 |
| 8 | A1 |

- **Knapp (Tinkercad):** det ene benet til pinnen, det andre til jord. Ingen motstand, `INPUT_PULLUP` fikser det.
- **Hall-sensor A3144 (fysisk, ikke bestemt ennå):** VCC til 5 V, GND til jord, OUT til pinnen. Heller ingen motstand.

**Test:** last inn `lyskryss.ino`. Trykk en knapp, og den klyngen skal få grønt innen ca. 13 s.

### Utrykningssignal

Ikke på Arduinoen lenger. Utrykningslampa har sitt eget lille kort med to NE555, helt uavhengig av krysset og konfliktvakta: trykk = blinker ca. 11 s, så slukker det av seg selv. Byggeoppskrift i [utrykning.md](utrykning.md).

## 5. Konfliktvakta

Se [konfliktvakt.md](konfliktvakt.md) for hvordan den virker og full pinnekobling. Feilsignalet (74HC14 pinne 6) går til Arduino **A3**.

## 6. Sjekk før strøm på

- [ ] Ingen IC sitter opp ned (hakket/prikken ved pinne 1)
- [ ] 100 nF ved hver IC
- [ ] Alle ubrukte port-innganger til jord
- [ ] Transistorbena sjekket
- [ ] Frihjulsdioder på relespolene, riktig vei
- [ ] Felles jord overalt
- [ ] Emitterbussen går til jord (direkte, eller via rele 2 NC)
