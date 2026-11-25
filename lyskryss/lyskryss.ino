// Lyskryss: 8 klynger, behovsstyrt, "lengst ventet" vinner.
// Arduino Uno + tre 74HC595 (24 lys) + 8 sensorer (trykknapper i Tinkercad).

// ===== MASKINVARE =====
const byte DATA = 8, KLOKKE = 9, LATCH = 10;
const byte KLYNGER = 8;
const byte SENSOR[KLYNGER] = {2, 3, 4, 5, 6, 7, A0, A1};

// ===== FASER: hvilke klynger som kan ha grønt SAMTIDIG =====
// bit 0 = klynge 1, bit 7 = klynge 8. FYLL INN DINE EGNE!
// Klynger i samme fase skal ALDRI kunne krysse hverandre.
const byte FASER[] = {
  0b00000011,  // fase 0: klynge 1 + 2
  0b00001100,  // fase 1: klynge 3 + 4
  0b00110000,  // fase 2: klynge 5 + 6
  0b11000000,  // fase 3: klynge 7 + 8
};
const byte ANTALL_FASER = sizeof(FASER);

// ===== TIDER (ms) =====
const unsigned long MIN_GRONN = 6000, MAKS_GRONN = 20000;
const unsigned long GUL_TID = 3000, ALTROD_TID = 2000, RODGUL_TID = 1500;

// ===== TILSTAND =====
enum Tilstand { GRONN, GUL, ALTROD, RODGUL };
Tilstand t = ALTROD;            // starter med alt rødt, som ekte kryss
byte aktiv = 255, neste = 0;    // 255 = ingen fase aktiv ennå
unsigned long tStart = 0;
bool venter[KLYNGER];
unsigned long ventetFra[KLYNGER];

bool iFase(byte f, byte k) {
  return f < ANTALL_FASER && (FASER[f] >> k & 1);
}

bool bil(byte k) {
  return digitalRead(SENSOR[k]) == LOW;
}

// Klynger som er i både gammel og ny fase holder grønt gjennom skiftet
bool erGronn(byte k) {
  if (t == GRONN) return iFase(aktiv, k);
  return iFase(aktiv, k) && iFase(neste, k);
}

void settAlleLys(unsigned long bits) {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, KLOKKE, MSBFIRST, bits >> 16);
  shiftOut(DATA, KLOKKE, MSBFIRST, bits >> 8);
  shiftOut(DATA, KLOKKE, MSBFIRST, bits);
  digitalWrite(LATCH, HIGH);
}

// Klynge k: rød = bit 3k, gul = bit 3k+1, grønn = bit 3k+2
void oppdaterLys() {
  unsigned long bits = 0;
  for (byte k = 0; k < KLYNGER; k++) {
    bool r = true, y = false, g = false;
    if (erGronn(k))                          { r = false; g = true; }
    else if (t == GUL && iFase(aktiv, k))    { r = false; y = true; }
    else if (t == RODGUL && iFase(neste, k)) { y = true; }
    bits |= (unsigned long)r << (3 * k);
    bits |= (unsigned long)y << (3 * k + 1);
    bits |= (unsigned long)g << (3 * k + 2);
  }
  settAlleLys(bits);
}

void bytt(Tilstand ny) {
  t = ny;
  tStart = millis();
  oppdaterLys();
}

void lesSensorer() {
  for (byte k = 0; k < KLYNGER; k++) {
    if (bil(k) && !venter[k] && !erGronn(k)) {
      venter[k] = true;
      ventetFra[k] = millis();
    }
  }
}

bool bilIAktivFase() {
  for (byte k = 0; k < KLYNGER; k++)
    if (iFase(aktiv, k) && bil(k)) return true;
  return false;
}

// Fasen med klyngen som har ventet lengst, eller -1 hvis ingen venter
int velgNeste() {
  int best = -1;
  unsigned long eldst = 0;
  for (byte f = 0; f < ANTALL_FASER; f++) {
    if (f == aktiv) continue;
    for (byte k = 0; k < KLYNGER; k++) {
      if (!iFase(f, k) || !venter[k]) continue;
      unsigned long w = millis() - ventetFra[k];
      if (best < 0 || w > eldst) { eldst = w; best = f; }
    }
  }
  return best;
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(KLOKKE, OUTPUT);
  pinMode(LATCH, OUTPUT);
  for (byte k = 0; k < KLYNGER; k++) pinMode(SENSOR[k], INPUT_PULLUP);
  Serial.begin(9600);
  bytt(ALTROD);
}

void loop() {
  lesSensorer();
  unsigned long dt = millis() - tStart;

  switch (t) {
    case GRONN: {
      int n = velgNeste();
      bool ferdig = !bilIAktivFase() || dt >= MAKS_GRONN;
      if (n >= 0 && dt >= MIN_GRONN && ferdig) { neste = n; bytt(GUL); }
      break;
    }
    case GUL:    if (dt >= GUL_TID)    bytt(ALTROD); break;
    case ALTROD: if (dt >= ALTROD_TID) bytt(RODGUL); break;
    case RODGUL:
      if (dt >= RODGUL_TID) {
        aktiv = neste;
        for (byte k = 0; k < KLYNGER; k++) if (iFase(aktiv, k)) venter[k] = false;
        bytt(GRONN);
        Serial.print("Gronnt: fase ");
        Serial.println(aktiv);
      }
      break;
  }
}
