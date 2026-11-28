# Lyskryss

[Norsk](README.no.md)

## What is it?

This is a light intersection model based on a real Norwegian light intersection. It features a total of 8 light groups (Green, Yellow, and Red), which is a total of 24 individually controllable lights. It also features hardwired protection against colliding lights turning on at the same time. 

## Why I made it

I made this partly to prepare for my immersion project at school, but also just to learn and have something real to build.

## How to use it

Send a signal to the controller at the light you want to turn green (this will most likely be done by a sensor like a hall sensor or button). The microcontroller will put your light in a queue, and give you green when ready. 

![Signal gantry, 3D model](modell/portal.png)

## Wiring

*The wiring diagrams below were generated with AI (Claude).*

![Junction layout](docs/images/junction.png)

![Main board](docs/images/main-board.png)

![Conflict monitor](docs/images/conflict-monitor.png)

![Emergency light board](docs/images/emergency-board.png)

Full diagram: `docs/koblingsnett.html`. Wiring guide, phases and conflict monitor notes are in `docs/` (Norwegian).

- Lights are **common anode**: one shared +5 V per signal head, the transistor pulls each cathode low.
- The conflict monitor's fault signal goes to Arduino **A3** (read only).
- The emergency light is **not** on the Arduino. It has its own board with two NE555s: press the button and it flashes for about 11 s (`docs/utrykning.md`).

## Files

- `lyskryss/lyskryss.ino` – firmware (Arduino Uno)
- `test_skiftregister/` – test for the 24 lights
- [`modell/trafikklys_V02.f3d`](modell/trafikklys_V02.f3d) – my 3D model (Fusion 360)
- [`modell/trafikklys.step`](modell/trafikklys.step) – STEP export of the 3D model
- `docs/utrykning.md` – emergency light board (2× NE555), Norwegian
- `verktoy/sjekk_faser.py` – checks that no phase has two conflicting greens
- `BOM.csv` – parts list

## BOM

Prices are AliExpress prices in NOK, before shipping. Kit prices are for the whole kit.

| Part | Qty | Used for | Link | Price (NOK) |
| --- | --- | --- | --- | --- |
| Arduino Uno | 1 | Main controller | Not in cart (may already have) |  |
| 74HC595 shift register (DIP-16) | 3 | 24 light outputs | [AliExpress](https://www.aliexpress.com/item/1005006595599045.html) | 59.17 (kit) |
| DIP-16 IC socket | 3 | Sockets for the 74HC595s | [AliExpress](https://www.aliexpress.com/item/1005012261830023.html) | 174.26 (kit) |
| NPN transistor 2N2222 or BC547 | 24 | One driver per light output | [AliExpress](https://www.aliexpress.com/item/1005001786519875.html) | 11.62 (100 pcs) |
| Resistor 1 kΩ | 24 | Base resistor per transistor | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (kit) |
| Resistor 220–330 Ω | 24 | Current limit per LED | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| LED red 5 mm | 8 | One per signal group | [AliExpress](https://www.aliexpress.com/item/1005006015810729.html) | 49.34 (kit) |
| LED yellow 5 mm | 8 | One per signal group | [AliExpress](https://www.aliexpress.com/item/1005006015810729.html) | 49.34 (same kit) |
| LED green 5 mm | 8 | One per signal group | [AliExpress](https://www.aliexpress.com/item/1005006015810729.html) | 49.34 (same kit) |
| Push button | 8 | Car sensor per signal group | [AliExpress](https://www.aliexpress.com/item/1005003727070886.html) | 5.52 (kit) |
| 28 AWG multi-core cable (5 m) | 1 | Board to signal heads (4 wires per head) | [AliExpress](https://www.aliexpress.com/item/1005003060792975.html) | 35.33 |
| 74HC32 quad OR (DIP-14) | 3 | OR trees and alarm collection | [AliExpress](https://www.aliexpress.com/item/1005006595599045.html) | 59.17 (same kit) |
| 74HC08 quad AND (DIP-14) | 2 | Alarms K1–K6 | [AliExpress](https://www.aliexpress.com/item/1005006595599045.html) | 59.17 (same kit) |
| 74HC14 hex Schmitt inverter (DIP-14) | 1 | Clean signal after RC filter; 555 reset | [AliExpress](https://www.aliexpress.com/item/1005006595599045.html) | 59.17 (same kit) |
| NE555 timer (DIP-8) | 1 | Flashing yellow (~1 Hz) | [AliExpress](https://www.aliexpress.com/item/1005006067125181.html) | 21.14 |
| DIP-14 IC socket | 6 | Sockets for logic ICs | [AliExpress](https://www.aliexpress.com/item/1005012261830023.html) | 174.26 (same kit) |
| DIP-8 IC socket | 1 | Socket for NE555 | [AliExpress](https://www.aliexpress.com/item/1005012261830023.html) | 174.26 (same kit) |
| Relay 5 V SPDT | 2 | Relay 1 latch; relay 2 cuts emitter bus | [AliExpress](https://www.aliexpress.com/item/1005011929532418.html) | 31.19 (kit) |
| NPN transistor 2N2222 | 1 | Relay driver | [AliExpress](https://www.aliexpress.com/item/1005001786519875.html) | 11.62 (same pack) |
| Diode 1N4007 | 2 | Flyback diode per relay coil | [AliExpress](https://www.aliexpress.com/item/1005009089638437.html) | 11.14 (pick 1N4007 variant) |
| Diode 1N4148 | 16 | Diode-OR on yellow transistor bases | [AliExpress](https://www.aliexpress.com/item/1005011766943016.html) | 19.67 |
| Push button NC (normally closed) | 1 | Reset | [AliExpress](https://www.aliexpress.com/item/1005013105921664.html) | 35.73 (kit) |
| Resistor 100 kΩ | 1 | RC filter (~0.2 s) | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Capacitor 2.2 µF ceramic | 1 | RC filter | [AliExpress](https://www.aliexpress.com/item/1005012290380278.html) | 87.08 (kit) |
| Resistor 10 kΩ | 1 | 555 timing | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Resistor 68 kΩ | 1 | 555 timing | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Capacitor 10 µF electrolytic | 1 | 555 timing | [AliExpress](https://www.aliexpress.com/item/1005011558946314.html) | 54.92 (kit) |
| Capacitor 10 nF ceramic | 1 | 555 control pin | [AliExpress](https://www.aliexpress.com/item/1005012290380278.html) | 87.08 (same kit) |
| NE555 timer (DIP-8) | 2 | Emergency board: #1 one-shot ~11 s; #2 flasher ~1 Hz | [AliExpress](https://www.aliexpress.com/item/1005006067125181.html) | 21.14 (same pack) |
| DIP-8 IC socket | 2 | Emergency board: Sockets for the two NE555s | [AliExpress](https://www.aliexpress.com/item/1005012261830023.html) | 174.26 (same kit) |
| Resistor 100 kΩ | 1 | Emergency board: One-shot timing (T = 1.1·R·C ≈ 11 s) | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Resistor 10 kΩ | 2 | Emergency board: Button pull-up; flasher R1 | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Resistor 68 kΩ | 1 | Emergency board: Flasher R2 | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Resistor 1 kΩ | 1 | Emergency board: Base resistor | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Resistor 220 Ω | 1 | Emergency board: Current limit for the lamp | [AliExpress](https://www.aliexpress.com/item/32636020144.html) | 46.52 (same kit) |
| Capacitor 100 µF electrolytic | 1 | Emergency board: One-shot timing | [AliExpress](https://www.aliexpress.com/item/1005011558946314.html) | 54.92 (same kit) |
| Capacitor 10 µF electrolytic | 1 | Emergency board: Flasher timing | [AliExpress](https://www.aliexpress.com/item/1005011558946314.html) | 54.92 (same kit) |
| Capacitor 10 nF ceramic | 2 | Emergency board: 555 control pins | [AliExpress](https://www.aliexpress.com/item/1005012290380278.html) | 87.08 (same kit) |
| Capacitor 100 nF ceramic | 2 | Emergency board: Decoupling at each 555 | [AliExpress](https://www.aliexpress.com/item/1005012290380278.html) | 87.08 (same kit) |
| NPN transistor 2N2222 | 1 | Emergency board: Lamp driver | [AliExpress](https://www.aliexpress.com/item/1005001786519875.html) | 11.62 (same pack) |
| LED red 5 mm | 1 | Emergency board: Emergency lamp U | [AliExpress](https://www.aliexpress.com/item/1005006015810729.html) | 49.34 (same kit) |
| Push button | 1 | Emergency board: Emergency button on the lid | [AliExpress](https://www.aliexpress.com/item/1005003727070886.html) | 5.52 (same kit) |
| Capacitor 100 nF ceramic | 6 | Decoupling at each IC | [AliExpress](https://www.aliexpress.com/item/1005012290380278.html) | 87.08 (same kit) |
| Capacitor 470 µF electrolytic 16 V | 1 | Bulk capacitor on 5 V rail | [AliExpress](https://www.aliexpress.com/item/1005011558946314.html) | 54.92 (same kit) |
| Power supply 5 V 2 A | 1 | Lights and relays | [AliExpress](https://www.aliexpress.com/item/1005003175825212.html) | 8.28 |
| DC barrel jack 2.1 mm (breadboard) | 1 | 5 V adapter into the breadboard | [AliExpress](https://www.aliexpress.com/item/32818058518.html) | 32.49 |
| Breadboard / stripboard + jumper wires | 1 | Prototyping | Not in cart (may already have) |  |

Map data © OpenStreetMap contributors (ODbL).
