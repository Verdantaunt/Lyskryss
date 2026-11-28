# 🚦 Lyskryss — demand-actuated traffic light model

🇳🇴 [Norsk](README.no.md)

<!-- ✏️ Write the sections marked TODO yourself, in your own words. -->

## What is it?

> This is a light intersection model based on a real Norwegian light intersection. It features a total of 8 light groups (Green, Yellow, and Red), which is a total of 24 individually controllable lights connected in parallel. It also features hardwired protection against colliding lights turning on at the same time. 

## Why I made it

> I made this partly to prepare for my immersion project at school, but also just to learn and have something real to build.

## How to use it

> Send a signal to the controller at the light you want to turn green (this will most likely be done by a sensor like a hall sensor or button). The microcontroller will put your light in a queue, and give you green when ready. 

![3D model of the base](modell/stl/3d_hele.png)

## Specs

| | |
| --- | --- |
| Junction | Fjøsangerveien × Lungegårdskaien / Agnes Mowinckels gate, Bergen, Norway |
| Controller | Arduino Uno |
| Lights | 24 (8 signal groups × red, yellow, green) via three 74HC595 shift registers |
| Sensors | 8 push buttons (D2–D7, A0, A1) |
| Phases | 6, checked against 14 conflicting pairs |
| Safety | Hardware conflict monitor: two conflicting greens → latched flashing yellow until reset |
| Extra | Emergency vehicle signal, flashes for 60 s (D12 / A2) |
| Base | 3D-printed, generated from OpenStreetMap data (4 tiles + 9 legs, or 1:60 in Fusion 360) |

## Wiring

Full wiring diagram: [`docs/koblingsnett.html`](docs/koblingsnett.html) (download and open in a browser).

**Layout of the junction, signal heads and sensors**

![Junction layout](docs/bilder/plata.png)

**Main board: Arduino, shift registers and 24 light channels**

![Main board](docs/bilder/hovedkort.png)

**Conflict monitor board**

![Conflict monitor](docs/bilder/konfliktvakt-kort.png)

## Signal groups and phases

| # | From | Movement |
| --- | --- | --- |
| 1 | North | Straight |
| 2 | North | Left to east |
| 3 | South | Right to east |
| 4 | South | Straight |
| 5 | East | Right to north |
| 6 | East | Left to south |
| 7 | West | Right to south |
| 8 | West | Straight + left to north |

Conflicting pairs (14): `1-6 1-7 1-8 2-3 2-4 2-6 2-8 3-8 4-5 4-6 4-8 5-8 6-7 6-8`

| Phase | Groups |
| --- | --- |
| 0 | 1 + 3 + 4 |
| 1 | 1 + 2 + 5 |
| 2 | 3 + 5 + 6 |
| 3 | 7 + 8 |
| 4 | 3 + 4 + 7 |
| 5 | 2 + 5 + 7 |

Light sequence (Norwegian): red → red+yellow (1.5 s) → green (6–20 s) → yellow (3 s) → all red (2 s).

## Running it in Tinkercad

1. Build the circuit in [Tinkercad Circuits](https://www.tinkercad.com/circuits) (see the wiring diagram).
2. Paste `test_skiftregister/test_skiftregister.ino` first to check all 24 lights.
3. Paste `lyskryss/lyskryss.ino` and start the simulation. Press the sensor buttons.

## Repository layout

| Path | Contents |
| --- | --- |
| `lyskryss/` | Firmware for the junction |
| `test_skiftregister/` | Test sketch, lights one lamp at a time |
| `modell/` | 3D base: STL for printing, STEP and DXF for Fusion 360, generator script |
| `docs/` | Wiring guide, conflict monitor, phases, parts list (Norwegian), wiring diagram |
| `verktoy/` | Phase checker and wiring diagram generator |
| `kart/` | OpenStreetMap data for the junction |
| `BOM.csv` | Bill of materials |

## Bill of materials

Also in [`BOM.csv`](BOM.csv).

| Part | Qty | Spares | Category | Used for | Link |
| --- | --- | --- | --- | --- | --- |
| Arduino Uno | 1 | 0 | Controller | Main controller | TODO |
| 74HC595 shift register (DIP-16) | 3 | 1 | Controller | 24 light outputs | TODO |
| DIP-16 IC socket | 3 | 0 | Controller | Sockets for the 74HC595s | TODO |
| NPN transistor 2N2222 or BC547 | 24 | 6 | Lights | One driver per light output | TODO |
| Resistor 1 kΩ | 24 | 6 | Lights | Base resistor per transistor | TODO |
| Resistor 220–330 Ω | 24 | 6 | Lights | Current limit per LED | TODO |
| LED red 5 mm | 8 | 4 | Lights | One per signal group | TODO |
| LED yellow 5 mm | 8 | 4 | Lights | One per signal group | TODO |
| LED green 5 mm | 8 | 4 | Lights | One per signal group | TODO |
| Push button | 8 | 2 | Sensors | Car sensor per signal group | TODO |
| Rainbow ribbon cable 26–28 AWG (3–5 m) | 1 | 0 | Lights | Board to signal heads (4 wires per head) | TODO |
| 74HC32 quad OR (DIP-14) | 3 | 1 | Conflict monitor | OR trees and alarm collection | TODO |
| 74HC08 quad AND (DIP-14) | 2 | 1 | Conflict monitor | Alarms K1–K6 | TODO |
| 74HC14 hex Schmitt inverter (DIP-14) | 1 | 1 | Conflict monitor | Clean signal after RC filter; 555 reset | TODO |
| NE555 timer (DIP-8) | 1 | 1 | Conflict monitor | Flashing yellow (~1 Hz) | TODO |
| DIP-14 IC socket | 6 | 1 | Conflict monitor | Sockets for logic ICs | TODO |
| DIP-8 IC socket | 1 | 1 | Conflict monitor | Socket for NE555 | TODO |
| Relay 5 V SPDT | 2 | 0 | Conflict monitor | Relay 1 latch; relay 2 cuts emitter bus | TODO |
| NPN transistor 2N2222 | 1 | 1 | Conflict monitor | Relay driver | TODO |
| Diode 1N4007 | 2 | 2 | Conflict monitor | Flyback diode per relay coil | TODO |
| Diode 1N4148 | 16 | 4 | Conflict monitor | Diode-OR on yellow transistor bases | TODO |
| Push button NC (normally closed) | 1 | 0 | Conflict monitor | Reset | TODO |
| Resistor 100 kΩ | 1 | 1 | Conflict monitor | RC filter (~0.2 s) | TODO |
| Capacitor 2.2 µF ceramic | 1 | 1 | Conflict monitor | RC filter | TODO |
| Resistor 10 kΩ | 1 | 1 | Conflict monitor | 555 timing | TODO |
| Resistor 68 kΩ | 1 | 1 | Conflict monitor | 555 timing | TODO |
| Capacitor 10 µF electrolytic | 1 | 1 | Conflict monitor | 555 timing | TODO |
| Capacitor 10 nF ceramic | 1 | 1 | Conflict monitor | 555 control pin | TODO |
| Capacitor 100 nF ceramic | 6 | 4 | Shared | Decoupling at each IC | TODO |
| Capacitor 470 µF electrolytic 16 V | 1 | 1 | Shared | Bulk capacitor on 5 V rail | TODO |
| Power supply 5 V 2 A | 1 | 0 | Shared | Lights and relays | TODO |
| Breadboard / stripboard + jumper wires | 1 | 0 | Shared | Prototyping | TODO |
| M3 x 12 countersunk screw + nut | 16 | 4 | Base | Joins base tiles to legs | TODO |
| PLA filament | 1 | 0 | Base | 4 base tiles + 9 legs | TODO |

---

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL).
