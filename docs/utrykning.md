# Utrykningskortet

Utrykningslampa har ingenting med resten av krysset å gjøre, så den har ikke noe i Arduinoen å gjøre heller. Den får sitt eget lille kort: **to NE555, en transistor og en knapp.** Trykk på knappen, så blinker lampa i ca. 11 sekunder og slukker av seg selv.

![Utrykningskortet: to NE555, knapp, transistor og lampe](bilder/utrykningskort.png)

*Skjemaet er generert med AI (Claude).*

## Slik virker det

Kortet er to 555-er som gjør hver sin jobb:

1. **555 #1 er en engangs-timer** (fint ord: *monostabil*). Trykker du på knappen, går utgangen (pinne 3) høy. Samtidig begynner 100 µF-kondensatoren å lade seg opp gjennom 100 kΩ. Når den har nådd 2/3 av 5 V, slipper 555-en utgangen lav igjen og tømmer kondensatoren. Tida blir **T = 1,1 · R · C = 1,1 · 100 000 Ω · 0,0001 F ≈ 11 s.**
2. **555 #2 er en blinker** (*astabil*). Den lader og tømmer 10 µF-kondensatoren om og om igjen, og utgangen hopper høy/lav ca. én gang i sekundet. Samme verdier som gult blink i konfliktvakta: 10 kΩ, 68 kΩ og 10 µF gir **f = 1,44 / ((10 kΩ + 2 · 68 kΩ) · 10 µF) ≈ 1 Hz.**
3. **Trikset:** utgangen på #1 går til RESET (pinne 4) på #2. RESET lav = #2 er død og utgangen er lav. RESET høy = #2 blinker. Så #2 blinker bare så lenge #1 teller ned.
4. **Lampa** drives av en 2N2222, akkurat som de andre lampene: felles anode, altså fast 5 V på lampa, og transistoren trekker katoden ned til jord når #2 er høy.

Ingen kode, ingen `millis()`, ingen ledning til Arduinoen. Den virker selv om Arduinoen er død.

## Deler

| Del | Antall | Hvor |
| --- | --- | --- |
| NE555 (DIP-8) | 2 | #1 timer, #2 blinker |
| DIP-8-sokkel | 2 | Én per 555 |
| Motstand 100 kΩ | 1 | Timer, tid |
| Motstand 10 kΩ | 2 | Pull-up på knappen, R1 i blinkeren |
| Motstand 68 kΩ | 1 | R2 i blinkeren |
| Motstand 1 kΩ | 1 | Basemotstand |
| Motstand 220 Ω | 1 | Strømbegrensning for lampa |
| Elektrolytt 100 µF | 1 | Timer, tid |
| Elektrolytt 10 µF | 1 | Blinker, tid |
| Keramisk 10 nF | 2 | Pinne 5 på hver 555 |
| Keramisk 100 nF | 2 | Avkobling, én tett ved hver 555 |
| NPN 2N2222 | 1 | Lampedriver |
| Rød LED 5 mm | 1 | Lampe U |
| Trykknapp | 1 | Utrykningsknapp |

Alt står også i [BOM.csv](../BOM.csv).

## Bygg det i Tinkercad

Lag en **egen krets** i Tinkercad, ikke i samme fil som krysset. Strøm: bruk **Power Supply** satt til 5 V (eller bare 5V og GND fra en Arduino, kun som strøm, uten kode). Bruk den lange skinna øverst som 5 V og den nederste som GND.

> 📌 555-en i Tinkercad heter **555 Timer**. Hold musa over et ben for å se pinnenavnet. Pinne 1 er ved hakket/prikken, og så går de rundt mot klokka: 1–4 på den ene siden, 5–8 tilbake på den andre.

### 555 #1 (timer)

| Pinne | Til |
| --- | --- |
| 1 GND | GND |
| 2 TRIG | 10 kΩ til 5 V, **og** knappen til GND |
| 3 OUT | Pinne 4 på 555 #2 |
| 4 RESET | 5 V |
| 5 CTRL | 10 nF til GND |
| 6 THR | Koble sammen med pinne 7 |
| 7 DIS | 100 kΩ til 5 V, **og** 100 µF til GND (minus mot GND) |
| 8 VCC | 5 V, og 100 nF mellom pinne 8 og GND |

### 555 #2 (blinker)

| Pinne | Til |
| --- | --- |
| 1 GND | GND |
| 2 TRIG | Koble sammen med pinne 6 |
| 3 OUT | 1 kΩ → basen på 2N2222 |
| 4 RESET | Pinne 3 på 555 #1 |
| 5 CTRL | 10 nF til GND |
| 6 THR | 10 µF til GND (minus mot GND) |
| 7 DIS | 10 kΩ til 5 V, **og** 68 kΩ til pinne 6 |
| 8 VCC | 5 V, og 100 nF mellom pinne 8 og GND |

### Lampa

| Fra | Til |
| --- | --- |
| 5 V | LED anode (langt ben) |
| LED katode (kort ben) | 220 Ω → kollektoren på 2N2222 |
| Emitteren på 2N2222 | GND |

På det ferdige kortet går anode og 220 Ω-siden ut i plugg **J10** (pinne 1 = +5 V, pinne 2 = U), og selve LED-en sitter i masta på sør-armen.

> 📌 Knappen i Tinkercad har fire ben, to og to henger sammen. Bruk to ben på skrå (diagonalt), så treffer du alltid riktig.

## Det du skal se

- **Ingenting** før du trykker. Lampa er av.
- **Trykk kort:** lampa blinker ca. én gang i sekundet, ca. 11 ganger, og slukker av seg selv etter rundt 11 s. Første blink er litt lengre enn resten (kondensatoren starter tom).
- **Trykk igjen mens den blinker:** ingenting skjer, tida starter ikke på nytt. 555-timeren gidder ikke det. Vent til den er ferdig.
- **Hold knappen inne lenger enn 11 s:** den blinker så lenge du holder, og slukker når du slipper.
- Tinkercad simulerer i sann tid (eller tregere), så 11 s kan føles lenge. Tålmodighet.

## Hvis noe er rart

- **Blinker ikke i det hele tatt:** sjekk at pinne 4 på #2 faktisk går til pinne 3 på #1. Koble pinne 4 på #2 rett til 5 V en stund: blinker den nå, er det timeren som er feil.
- **Lyser fast i stedet for å blinke:** pinne 2 og 6 på #2 er ikke koblet sammen, eller 10 µF står feil vei.
- **Slukker aldri:** knappen er koblet til 5 V i stedet for GND, eller pull-upen mangler, så pinne 2 på #1 er lav hele tida.
- **Tida er feil:** elektrolytter kan være ±20 %, så 9–13 s er normalt. Vil du ha nærmere 10 s, bytt 100 kΩ med 91 kΩ (eller 82 kΩ + 10 kΩ i serie).
- **Blinker en runde når du slår på strømmen (fysisk):** kjent 555-greie. Fiks: på 555 #1, koble pinne 4 til 5 V via 10 kΩ i stedet for rett, og sett 10 µF fra pinne 4 til GND. Da holdes timeren av de første brøkdelene av et sekund.

## Andre måter

- **NE556** er to 555 i én brikke (14 ben). Samme kobling, færre brikker, men du har allerede ti NE555, så det er ingen grunn til å kjøpe den.
- **To lamper som blinker annenhver gang:** går fint med én ekstra transistor. Ikke tegnet, si fra hvis du vil ha det.
