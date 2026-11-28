# Bakken til krysset (3D-print)

Bakken er laget rett fra OpenStreetMap-dataene for Fjøsangerveien × Lungegårdskaien / Agnes Mowinckels gate, med samme geometri som koblingsnettet.

![oversikt](stl/oversikt.png)

![3D](stl/3d_hele.png)

## Hva du får (standard: 1:350, Bambu P1S)

| Fil | Antall | Hva |
|---|---|---|
| `stl/flis_A1.stl` | 1 | nordvest |
| `stl/flis_A2.stl` | 1 | nordøst (elektronikken står under her) |
| `stl/flis_B1.stl` | 1 | sørvest |
| `stl/flis_B2.stl` | 1 | sørøst |
| `stl/ben.stl` | 9 | ben, 50 mm høye |

* Hele krysset blir 429 × 400 mm. Hver flis er 214 × 200 mm, og tykkelsen er 3,5 mm vegbane pluss 1,5 mm fortau.
* Vegbanen ligger lavest. Fortau, refuger og øyer stikker 1,5 mm opp, så fortauskantene kommer automatisk.
* Feltlinjer, stopplinjer, gangfelt og bybaneskinner er 0,4 mm dype riller. Fyll dem med hvit maling eller tusj.
* Hull: 8 mastehull (L1–L8, 6,5 mm) og 8 sensorhull (S1–S8, 7 mm). Ledningene går rett ned gjennom hullene og under plata.
* Hver flis har et M3-hull 8 mm inn fra hvert hjørne, med forsenkning til senkskrue. Benene står under hjørnene og holder flisene sammen: der fire fliser møtes, tar ett ben alle fire.

## Til Fusion 360

| Fil | Hva |
|---|---|
| `stl/bakke_hel.step` | hele bakken som én solid, uten skjøter og skruehull. Bruk denne som base å designe videre på |
| `stl/flis_A1.step` … `flis_B2.step` | flisene som solider, med skruehull |
| `stl/ben.step` | benet |
| `stl/bakke_skisse.dxf` | 2D-tegning i mm med lag: KANT, FLISER, VEG, OPPMERKING, MAST, SENSOR, SKRUER, TEKST |

* **STEP:** gå til File → Open → Open from my computer, eller Insert → Insert Mesh/CAD. Du får en ekte solid som du kan kutte, ekstrudere og bore i. Origo er sørvest-hjørnet, X peker mot øst, Y mot nord, og alt er i mm.
* **DXF:** gå til Insert → Insert DXF og velg et plan. Du får alle omriss og hull som en skisse som du kan ekstrudere fra eller tegne oppå.
* Vegkantene er mange korte rette linjer, ikke buer, siden de kommer fra kartdata. Fusion takler det fint, men det kan gå litt tregt.

## 1:60 med L4-portal (mappa `1-60/`)

Signalportalen til L4 har en 200 mm øverste bjelke og en hjørnekloss på hver side. I 1:60 spenner den akkurat over de tre feltene nordover, med bena på refugen og øya.

* Hele utsnittet blir 2500 × 2333 mm. Det er meningen at du skal kutte det til selv i Fusion.
* `bakke_hel_portal_origo.step` og `bakke_skisse_portal_origo.dxf` har origo midt i det høyre portalbenet (`--portal-origo hoyre`), og det andre benet står på X = −215 mm. Bjelken ligger langs X. Filene er rotert 180° (`--portal-roter 180`), så −Y peker i kjøreretningen nordover og lampene havner på riktig side. Origo ligger i vegbanen, 3,5 mm over undersiden av plata.
* Portalbena får kvadratiske hull på 14,4 mm med 215 mm mellom sentrene. Det er regnet med 15 mm hjørneklosser og 14 mm ben, begge anslått fra bildet. Laget heter PORTAL_L4.
* Mast- og sensorhullene har de samme mm-målene som før, siden delene dine ikke blir større.

```
python3 lag_bakke.py --skala 60 --portal-l4 200 --portal-kloss 15 --portal-ben 14 --portal-roter 180 --portal-origo hoyre --bare-fusion --ut 1-60
```

## Printing

* **Fliser:** legg dem flatt med fortauet opp. Det trengs ingen support. 0,2 mm lagtykkelse og 15 % infill holder fint.
* **Ben:** print dem stående (foten ned). Det trengs ingen support. Toppen bygger bro over armene på krysset.
* **Montering:** M3 × 12 senkskrue ovenfra gjennom flisa og benets topp, med mutter under. Det trengs 4 skruer i midten, 2 på hver kantskjøt og 1 i hvert hjørne, altså 16 skruer og muttere.

## Lage den på nytt med andre mål

```
pip install shapely manifold3d numpy matplotlib
python3 lag_bakke.py --help
python3 lag_bakke.py --skala 300 --mast 8 --sensor 10 --benhoyde 60
python3 lag_bakke.py --utrykning        # tar med hull til utrykningslampa
python3 lag_bakke.py --fusion           # lager også STEP + DXF (pip install cadquery ezdxf)
```

Skriptet deler opp i så mange fliser som trengs (`--flis 240` er største side) og sier fra hvis et hull havner nær en skjøt.

Kartdata © OpenStreetMap-bidragsytere (ODbL).
