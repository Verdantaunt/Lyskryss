#!/usr/bin/env python3
"""Sjekker FASER i lyskryss.ino mot konfliktlista.

Leser konfliktparene fra kommentaren «Konflikter (14 par): 1-6 1-7 ...» og
bitmaskene fra FASER[] i samme fil, og klager hvis:
  - to klynger i samme fase står i konfliktlista (= de kan krasje)
  - en klynge ikke er med i noen fase (= den får aldri grønt)

Bruk:  python3 verktoy/sjekk_faser.py [sti/til/lyskryss.ino]
Kjøres også automatisk på GitHub for hver push (se .github/workflows).
"""
import re
import sys
from pathlib import Path

KLYNGER = 8
sti = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "lyskryss" / "lyskryss.ino"
kode = sti.read_text(encoding="utf-8")

# Konfliktparene fra kommentaren
m = re.search(r"Konflikter \(\d+ par\):\s*([\d\s-]+)", kode)
if not m:
    sys.exit("Fant ikke «Konflikter (N par): ...» i koden.")
konflikter = {tuple(sorted(map(int, p.split("-")))) for p in m.group(1).split()}

# Bitmaskene i FASER[]
m = re.search(r"FASER\[\]\s*=\s*\{(.*?)\};", kode, re.S)
if not m:
    sys.exit("Fant ikke FASER[] i koden.")
innhold = re.sub(r"//.*", "", m.group(1))
faser = [int(tall, 0) for tall in re.findall(r"0b[01]+|0x[0-9a-fA-F]+|\d+", innhold)]

feil = 0
print(f"{len(konflikter)} konfliktpar, {len(faser)} faser\n")
for f, maske in enumerate(faser):
    med = [k + 1 for k in range(KLYNGER) if maske >> k & 1]
    krasj = [(a, b) for i, a in enumerate(med) for b in med[i + 1:] if (a, b) in konflikter]
    status = "OK" if not krasj else "KRASJ: " + ", ".join(f"{a}-{b}" for a, b in krasj)
    print(f"  fase {f}: {'+'.join(map(str, med)):<8} {status}")
    feil += len(krasj)

uten = [k + 1 for k in range(KLYNGER) if not any(maske >> k & 1 for maske in faser)]
if uten:
    print(f"\nKlynge {', '.join(map(str, uten))} er ikke med i noen fase og får aldri grønt.")
    feil += len(uten)

if feil:
    print(f"\n{feil} feil. Ikke last dette inn i et kryss med ekte biler.")
    sys.exit(1)
print("\nAlt OK. Ingen faser lar to konflikterende klynger ha grønt samtidig.")
