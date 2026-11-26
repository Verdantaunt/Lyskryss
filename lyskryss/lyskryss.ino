// Lyskryss: 8 klynger, behovsstyrt, "lengst ventet" vinner.
// Arduino Uno + tre 74HC595 (24 lys) + 8 sensorer (trykknapper i Tinkercad).

// ===== MASKINVARE =====
const byte DATA = 8, KLOKKE = 9, LATCH = 10;
const byte KLYNGER = 8;
const byte SENSOR[KLYNGER] = {2, 3, 4, 5, 6, 7, A0, A1};

// ===== UTRYKNINGSSIGNAL (helt uavhengig av krysset) =====
// Knapp = utrykningskjøretøy kjører ut. Rødt lys blinker en stund, så slukker det.
const byte UTRYKNING_KNAPP = A2;   // knapp til jord, INPUT_PULLUP
const byte UTRYKNING_LYS = 12;     // rød LED via 220 Ω (eller transistor)
const unsigned long UTRYKNING_TID = 60000, BLINK_TID = 500;
bool utrykning = false;
unsigned long utrykningStart = 0;

// ===== KLYNGER (Fjøsangerveien × Lungegårdskaien) =====
//  1: nord, rett fram                    5: øst, høyre mot nord
//  2: nord, venstre mot øst               6: øst, venstre mot sør
//  3: sør, høyre mot øst                  7: vest, høyre mot sør
//  4: sør, rett fram                      8: vest, rett fram + venstre mot nord
//
// Konflikter (14 par): 1-6 1-7 1-8 2-3 2-4 2-6 2-8 3-8 4-5 4-6 4-8 5-8 6-7 6-8

// ===== FASER: hvilke klynger som kan ha grønt SAMTIDIG =====
// bit 0 = klynge 1, bit 7 = klynge 8.
// Klynger i samme fase skal ALDRI kunne krysse hverandre.
// Hver klynge MÅ være med i minst én fase, ellers får den aldri grønt.
const byte FASER[] = {
  0b00001101,  // fase 0: 1+3+4  nord/sør rett fram, sør høyre
  0b00010011,  // fase 1: 1+2+5  alt fra nord, øst høyre
  0b00110100,  // fase 2: 3+5+6  alt fra øst, sør høyre
  0b11000000,  // fase 3: 7+8    alt fra vest
  0b01001100,  // fase 4: 3+4+7  alt fra sør, vest høyre
  0b01010010,  // fase 5: 2+5+7  nord venstre, øst og vest høyre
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

// Velger neste fase, eller -1 hvis ingen venter:
// 1) finn klyngen som har ventet lengst
// 2) blant fasene den er med i, ta den som gir grønt til flest ventende
int velgNeste() {
  int eldst = -1;
  unsigned long lengst = 0;
  for (byte k = 0; k < KLYNGER; k++) {
    if (!venter[k]) continue;
    unsigned long w = millis() - ventetFra[k];
    if (eldst < 0 || w > lengst) { lengst = w; eldst = k; }
  }
  if (eldst < 0) return -1;

  int best = -1;
  byte flest = 0;
  for (byte f = 0; f < ANTALL_FASER; f++) {
    if (f == aktiv || !iFase(f, eldst)) continue;
    byte antall = 0;
    for (byte k = 0; k < KLYNGER; k++)
      if (iFase(f, k) && venter[k]) antall++;
    if (best < 0 || antall > flest) { flest = antall; best = f; }
  }
  return best;
}

// Trykk (eller hold) starter/forlenger blinkingen. Bryr seg ikke om resten av krysset.
void oppdaterUtrykning() {
  if (digitalRead(UTRYKNING_KNAPP) == LOW) {
    utrykning = true;
    utrykningStart = millis();
  }
  if (utrykning && millis() - utrykningStart >= UTRYKNING_TID) utrykning = false;
  bool pa = utrykning && (millis() / BLINK_TID) % 2 == 0;
  digitalWrite(UTRYKNING_LYS, pa);
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(KLOKKE, OUTPUT);
  pinMode(LATCH, OUTPUT);
  for (byte k = 0; k < KLYNGER; k++) pinMode(SENSOR[k], INPUT_PULLUP);
  pinMode(UTRYKNING_KNAPP, INPUT_PULLUP);
  pinMode(UTRYKNING_LYS, OUTPUT);
  Serial.begin(9600);
  bytt(ALTROD);
}

void loop() {
  oppdaterUtrykning();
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
