# CLAUDE.md

Arduino-lyskryss bygget av Leander (vg1 elektro). Svar på norsk bokmål, direkte og uformelt, kort og handlingsrettet. Han lærer Arduino-programmering underveis: forklar nye begreper enkelt, gjerne med eksempler.

## Prosjektet

- Mål: modell av et ekte norsk lyskryss med 8 klynger (signalgrupper), behovsstyrt, der klyngen som har ventet lengst får grønt neste.
- Plattform: Arduino Uno, testes i Tinkercad Circuits først. Ikke bytt plattform (ESP32 o.l.) med mindre han ber om det.
- Lys: 24 utganger via tre lenkede 74HC595 (DATA D8, KLOKKE D9, LATCH D10). Klynge k: rød bit 3k, gul 3k+1, grønn 3k+2. Hver utgang driver en NPN-transistor.
- Sensorer: D2–D7, A0, A1, `INPUT_PULLUP`, LOW = bil.
- Konfliktvakt: egen hardware-logikk (AND/OR-porter, RC-filter, selvholdende relé, 555 gult blink). Arduinoen skal aldri styre den.

## Kode

- `lyskryss/lyskryss.ino`: tilstandsmaskin GRONN → GUL → ALTROD → RODGUL → GRONN. Fasene i `FASER` (bitmaske per fase). Min/maks grønn, felles grønt gjennom skifte for klynger i både gammel og ny fase.
- `test_skiftregister/test_skiftregister.ino`: tenner én og én lampe.

## Regler

- Norsk lysrekke: rødt → rød+gul → grønt → gult → rødt, med alt-rødt mellom faser.
- Ingen `delay()` i kryss-logikken; bruk `millis()`.
- Tinkercad støtter ikke egne biblioteker: alt må ligge i én `.ino`.
- Arduino lager automatiske funksjonsprototyper før egne `struct`-typer: ikke la funksjoner ta en `struct` som parameter.
- Klynger i samme fase skal aldri kunne krysse hverandre. Endringer i `FASER` skal sjekkes mot konfliktmatrisen.
- Åpent: hvilke 8 klynger det er og konfliktmatrisen er ikke bestemt ennå.
