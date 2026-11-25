// Testkode: skrur på én av de 24 lampene om gangen.
// Lyser feil lampe? Sjekk Serial Monitor for hvilken den TRODDE den skrudde på.

const byte DATA = 8, KLOKKE = 9, LATCH = 10;

void settAlleLys(unsigned long bits) {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, KLOKKE, MSBFIRST, bits >> 16);
  shiftOut(DATA, KLOKKE, MSBFIRST, bits >> 8);
  shiftOut(DATA, KLOKKE, MSBFIRST, bits);
  digitalWrite(LATCH, HIGH);
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(KLOKKE, OUTPUT);
  pinMode(LATCH, OUTPUT);
  Serial.begin(9600);
  settAlleLys(0);
}

void loop() {
  const char* farge[] = {"rod", "gul", "gronn"};
  for (byte n = 0; n < 24; n++) {
    settAlleLys(1UL << n);
    Serial.print("Klynge ");
    Serial.print(n / 3 + 1);
    Serial.print(" ");
    Serial.println(farge[n % 3]);
    delay(400);  // greit her: dette er en test, ikke et kryss
  }
}
