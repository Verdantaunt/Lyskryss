# 🚦 Lyskryss

🇬🇧 [English](README.md)

[![Sjekk](https://github.com/Verdantaunt/lyskryss/actions/workflows/sjekk.yml/badge.svg)](https://github.com/Verdantaunt/lyskryss/actions/workflows/sjekk.yml)

Behovsstyrt lyskryss med Arduino Uno. Modell av **Fjøsangerveien × Lungegårdskaien / Agnes Mowinckels gate** i Bergen, laget som fordypningsprosjekt på vg1 elektro.

8 klynger (signalgrupper), 24 lys via tre 74HC595-skiftregistre, én sensor per klynge, og en konfliktvakt i hardware som Arduinoen ikke har noe den skulle sagt over. Klyngen som har ventet lengst får grønt neste. Bygges og testes først i Tinkercad, så fysisk.

![Krysset sett ovenfra med lys, sensorer og kabelføring](docs/bilder/plata.png)

## Kort fortalt

| | |
| --- | --- |
| Kryss | Fjøsangerveien × Lungegårdskaien / Agnes Mowinckels gate, Bergen |
| Plattform | Arduino Uno, testes i Tinkercad Circuits |
| Lys | 24 (8 klynger × rød, gul, grønn) via tre 74HC595 |
| Sensorer | 8 trykknapper i Tinkercad (D2–D7, A0, A1) |
| Faser | 6, sjekket mot 14 konfliktpar |
| Sikkerhet | Konfliktvakt i hardware: gult blink og låst ved to konflikterende grønne |
| Ekstra | Utrykningssignal som blinker 60 s (D12 / A2) |

## Slik henger det sammen

```mermaid
flowchart LR
    S["8 sensorer"] -->|"D2–D7, A0, A1"| A["Arduino Uno"]
    A -->|"D8 data, D9 klokke, D10 latch"| R["3× 74HC595"]
    R -->|"24 utganger"| T["24 transistorer"] --> L["24 lamper"]
    R -->|"8 grønne"| V["Konfliktvakt"]
    V -->|"feil: kutt rødt/grønt"| T
    V -->|"feil: gult blink"| T
```

## Kjør det i Tinkercad

1. Lag en ny krets i [Tinkercad Circuits](https://www.tinkercad.com/circuits) med en Arduino Uno og tre 74HC595 (se [koblingsguiden](docs/koblingsguide.md)).
2. Åpne **Kode → Tekst**, slett det som står der, og lim inn hele `lyskryss/lyskryss.ino`. Tinkercad har ingen filimport og tar ikke egne biblioteker, derfor ligger alt i én fil.
3. Start simuleringen og trykk på sensorknappene. Serial Monitor sier hvilken fase som får grønt.

Start med `test_skiftregister/test_skiftregister.ino` for å sjekke at alle 24 lampene sitter riktig før du kjører hele krysset.

## Filer

| Hvor | Hva |
| --- | --- |
| [`lyskryss/lyskryss.ino`](lyskryss/lyskryss.ino) | Hele krysset |
| [`test_skiftregister/`](test_skiftregister/test_skiftregister.ino) | Tenner én og én av de 24 lampene |
| [`docs/klynger-og-faser.md`](docs/klynger-og-faser.md) | Klyngene, konfliktmatrisen, fasene og hvordan neste fase velges |
| [`docs/koblingsguide.md`](docs/koblingsguide.md) | Hver ledning, i rekkefølgen du bør koble dem |
| [`docs/konfliktvakt.md`](docs/konfliktvakt.md) | Sikkerhetskretsen: porter, filter, releer og 555 |
| [`docs/innkjopsliste.md`](docs/innkjopsliste.md) | Alle deler, med reserver |
| [`docs/koblingsnett.html`](docs/koblingsnett.html) | Fullt koblingsnett (last ned og åpne i nettleseren) |
| [`verktoy/sjekk_faser.py`](verktoy/sjekk_faser.py) | Sjekker at ingen fase lar to konflikterende klynger ha grønt |
| [`verktoy/lag_koblingsnett.py`](verktoy/lag_koblingsnett.py) | Lager `koblingsnett.html` på nytt |
| [`kart/krysset.osm`](kart/krysset.osm) | Kartdata for krysset fra OpenStreetMap |

## Klynger og faser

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

Fasene: **0:** 1+3+4 · **1:** 1+2+5 · **2:** 3+5+6 · **3:** 7+8 · **4:** 3+4+7 · **5:** 2+5+7. Konfliktmatrisen og resten står i [klynger-og-faser.md](docs/klynger-og-faser.md).

## Slik tenker krysset

- **Lysrekke (norsk):** rødt → rød+gul (1,5 s) → grønt → gult (3 s) → alt rødt (2 s).
- **Minimum / maks grønn:** 6 s / 20 s. Står det bil hos den som har grønt, holdes grønt til maks.
- **Lengst ventet:** sensor setter et venteflagg og starter en klokke. Klyngen som har ventet lengst bestemmer, og blant fasene den er med i velges den som gir grønt til flest ventende.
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
| D0, D1 | Ikke bruk (Serial Monitor) |

Klynge k (fra 0): rød = bit 3k, gul = 3k+1, grønn = 3k+2. Hele tabellen over alle 24 utganger står i [koblingsguiden](docs/koblingsguide.md#alle-24-utgangene).

## Automatiske sjekker

Ved hver push kjører GitHub to ting (fanen **Actions**):

- **FASER mot konfliktlista:** `verktoy/sjekk_faser.py` leser `FASER` og konfliktlista rett fra `lyskryss.ino` og feiler hvis to klynger som krasjer havner i samme fase.
- **Kompiler for Arduino Uno:** sjekker at begge sketchene faktisk kompilerer.

Grønt merke øverst = alt OK. Rødt = noe er fucka, klikk på det for å se hva.

Vil du sjekke fasene lokalt: `python3 verktoy/sjekk_faser.py`

## Status

- [x] Ett lys med transistorer og fast lysrekke
- [x] Kode for hele krysset skrevet
- [x] Klynger, konfliktmatrise og faser bestemt
- [x] Koblingsnett og koblingsguide
- [ ] Skiftregistre + 24 lys i Tinkercad
- [ ] 8 sensorer
- [ ] Hele krysset testet
- [ ] Konfliktvakt, ett par → alle par
- [ ] Fysisk bygg

## Åpne spørsmål

- Lampene: felles anode (som nå) eller felles katode?
- Utrykningssignal: én lampe, eller to som blinker annenhver gang?
- Sensor fysisk: Hall-sensor (A3144 + magnet under bilene) eller knapp?
- Ekte tider for gul, alt rødt og rød+gul kan måles på krysset fra Bybanen.

---

Kartdata © [OpenStreetMap](https://www.openstreetmap.org/copyright)-bidragsytere (ODbL).
