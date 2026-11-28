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

Full diagram: `docs/koblingsnett.html`. Wiring guide, phases and conflict monitor notes are in `docs/` (Norwegian).

## Files

- `lyskryss/lyskryss.ino` – firmware (Arduino Uno)
- `test_skiftregister/` – test for the 24 lights
- [`modell/trafikklys_V02.f3d`](modell/trafikklys_V02.f3d) – my 3D model (Fusion 360)
- [`modell/trafikklys.step`](modell/trafikklys.step) – STEP export of the 3D model
- `verktoy/sjekk_faser.py` – checks that no phase has two conflicting greens
- `BOM.csv` – parts list

## BOM

| Part | Qty | Used for | Link |
| --- | --- | --- | --- |
| Arduino Uno | 1 | Main controller | TODO |
| 74HC595 shift register (DIP-16) | 3 | 24 light outputs | TODO |
| DIP-16 IC socket | 3 | Sockets for the 74HC595s | TODO |
| NPN transistor 2N2222 or BC547 | 24 | One driver per light output | TODO |
| Resistor 1 kΩ | 24 | Base resistor per transistor | TODO |
| Resistor 220–330 Ω | 24 | Current limit per LED | TODO |
| LED red 5 mm | 8 | One per signal group | TODO |
| LED yellow 5 mm | 8 | One per signal group | TODO |
| LED green 5 mm | 8 | One per signal group | TODO |
| Push button | 8 | Car sensor per signal group | TODO |
| Rainbow ribbon cable 26–28 AWG (3–5 m) | 1 | Board to signal heads (4 wires per head) | TODO |
| 74HC32 quad OR (DIP-14) | 3 | OR trees and alarm collection | TODO |
| 74HC08 quad AND (DIP-14) | 2 | Alarms K1–K6 | TODO |
| 74HC14 hex Schmitt inverter (DIP-14) | 1 | Clean signal after RC filter; 555 reset | TODO |
| NE555 timer (DIP-8) | 1 | Flashing yellow (~1 Hz) | TODO |
| DIP-14 IC socket | 6 | Sockets for logic ICs | TODO |
| DIP-8 IC socket | 1 | Socket for NE555 | TODO |
| Relay 5 V SPDT | 2 | Relay 1 latch; relay 2 cuts emitter bus | TODO |
| NPN transistor 2N2222 | 1 | Relay driver | TODO |
| Diode 1N4007 | 2 | Flyback diode per relay coil | TODO |
| Diode 1N4148 | 16 | Diode-OR on yellow transistor bases | TODO |
| Push button NC (normally closed) | 1 | Reset | TODO |
| Resistor 100 kΩ | 1 | RC filter (~0.2 s) | TODO |
| Capacitor 2.2 µF ceramic | 1 | RC filter | TODO |
| Resistor 10 kΩ | 1 | 555 timing | TODO |
| Resistor 68 kΩ | 1 | 555 timing | TODO |
| Capacitor 10 µF electrolytic | 1 | 555 timing | TODO |
| Capacitor 10 nF ceramic | 1 | 555 control pin | TODO |
| Capacitor 100 nF ceramic | 6 | Decoupling at each IC | TODO |
| Capacitor 470 µF electrolytic 16 V | 1 | Bulk capacitor on 5 V rail | TODO |
| Power supply 5 V 2 A | 1 | Lights and relays | TODO |
| Breadboard / stripboard + jumper wires | 1 | Prototyping | TODO |

Map data © OpenStreetMap contributors (ODbL).
