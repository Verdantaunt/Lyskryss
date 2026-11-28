# CLAUDE.md

Arduino-lyskryss bygget av Leander (vg1 elektro). Svar på norsk bokmål, direkte og uformelt, kort og handlingsrettet. Han lærer Arduino-programmering underveis: forklar nye begreper enkelt, gjerne med eksempler.

## Prosjektet

- Mål: modell av et ekte norsk lyskryss med 8 klynger (signalgrupper), behovsstyrt, der klyngen som har ventet lengst får grønt neste.
- Plattform: Arduino Uno, testes i Tinkercad Circuits først. Ikke bytt plattform (ESP32 o.l.) med mindre han ber om det.
- Lys: 24 utganger via tre lenkede 74HC595 (DATA D8, KLOKKE D9, LATCH D10). Klynge k: rød bit 3k, gul 3k+1, grønn 3k+2. Hver utgang driver en NPN-transistor.
- Sensorer: D2–D7, A0, A1, `INPUT_PULLUP`, LOW = bil.
- Lamper: felles anode (bestemt 28. nov 2026). +5 V felles per mast, transistoren trekker katoden ned.
- Utrykningssignal: IKKE på Arduinoen. Eget kort med to NE555 (monostabil ~11 s styrer RESET på astabil ~1 Hz), knapp → blinker ~11 s. Se `docs/utrykning.md`.
- Feilsignal fra konfliktvakta (74HC14 pinne 6) til A3, høy = feil. Arduinoen bare leser.
- Konfliktvakt: egen hardware-logikk (AND/OR-porter, RC-filter, selvholdende relé, 555 gult blink). Arduinoen skal aldri styre den.

## Kode

- `lyskryss/lyskryss.ino`: tilstandsmaskin GRONN → GUL → ALTROD → RODGUL → GRONN. Fasene i `FASER` (bitmaske per fase). Min/maks grønn, felles grønt gjennom skifte for klynger i både gammel og ny fase.
- `test_skiftregister/test_skiftregister.ino`: tenner én og én lampe.
- `docs/`: koblingsguide, konfliktvakt, klynger og faser, koblingsnett.html. `BOM.csv` i rota er delelista. Leander vil bare ha det essensielle i repoet.
- `verktoy/sjekk_faser.py`: sjekker `FASER` mot konfliktlista i koden. Kjører i GitHub Actions sammen med kompilering for Uno.

## Regler

- Norsk lysrekke: rødt → rød+gul → grønt → gult → rødt, med alt-rødt mellom faser.
- Ingen `delay()` i kryss-logikken; bruk `millis()`.
- Tinkercad støtter ikke egne biblioteker: alt må ligge i én `.ino`.
- Arduino lager automatiske funksjonsprototyper før egne `struct`-typer: ikke la funksjoner ta en `struct` som parameter.
- Klynger i samme fase skal aldri kunne krysse hverandre. Endringer i `FASER` skal sjekkes mot konfliktmatrisen.
- Velg neste fase: klyngen som har ventet lengst bestemmer, blant fasene den er med i velges den som gir grønt til flest ventende.

## Klynger og konflikter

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

Konfliktpar (14): 1-6 1-7 1-8 2-3 2-4 2-6 2-8 3-8 4-5 4-6 4-8 5-8 6-7 6-8. Fotgjengere er ikke med ennå (trenger en fjerde 595). Ingen bevegelse går mot vest: bussen som svinger dit er bevisst utelatt.
