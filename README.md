# 3D Fuglelyd Visualisering

En real-time 3D-visualisering af fuglelyde i Pygame med OpenGL.

## Funktioner

- **3D-mapping af lyddata:**
  - **X-akse (vandret):** Amplitude/lydstyrke (lav = venstre, høj = højre)
  - **Y-akse (lodret):** Spektral bandwidth (smal = ned, bred = op)
  - **Z-akse (dybde):** Frekvens (lav = tæt på, høj = langt væk)

- **Retningsbaseret farvesystem:**
  - **RØD:** Bevægelse primært langs X-akse (amplitude ændres)
  - **GRØN:** Bevægelse primært langs Y-akse (spektral bandwidth ændres)
  - **BLÅ:** Bevægelse primært langs Z-akse (frekvens ændres)
  - **Blandingsfarver:** Når bevægelse sker i flere retninger samtidig (f.eks. gul = rød+grøn)
  - Farven viser altså **hvilken retning** lyden bevæger sig i 3D-rummet

- **Dynamisk trace-effekt:**
  - Punkter plottes sekventielt mens lyden afspilles
  - Fade-out over 3 sekunder med glow-effekt
  - Distinkt farvekodning baseret på bevægelsesretning

- **Interaktiv kamera:**
  - Træk med musen for at rotere 3D-rummet
  - Se lydens "rejse" fra forskellige vinkler

## Installation

1. Installer nødvendige pakker:
```bash
pip install -r requirements.txt
```

2. Placér dine lydfiler i `lyd/` mappen:
```bash
# Kopier dine lydfiler til lyd/ mappen
cp /sti/til/dine/lydfiler/*.wav lyd/
```

Understøttede formater: `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`

## Brug

1. Kør visualiseringen:
```bash
python bird_sound_3d_visualizer.py
```

2. Programmet viser alle tilgængelige lydfiler og starter med den første

3. **Skift mellem filer direkte i visualiseringen med tast 1-4!**

### Kontroller:
- **Tast 1-4 (eller flere):** Skift direkte mellem lydfiler uden at lukke vinduet
- **Museknap (træk):** Roter kameraet i 3D-rummet
- **Musescroll (op/ned):** Zoom ind/ud (range: -2 til -50)
- **SPACE:** Genstart nuværende visualisering
- **ESC:** Afslut program

## Hvordan det virker

1. **Lydanalyse:** Librosa analyserer lydfilen og extraherer:
   - Spektral centroid (dominant frekvens) → Z-akse
   - RMS amplitude (lydstyrke) → X-akse
   - Spektral bandwidth (frekvens-spredning) → Y-akse

2. **3D-mapping:** Data normaliseres og mappes til 3D-koordinater

3. **Retningsberegning:** For hvert punkt beregnes bevægelsen fra forrige punkt:
   - ΔX (amplitudeændring) → Rød kanal
   - ΔY (bandwidth-ændring) → Grøn kanal
   - ΔZ (frekvensændring) → Blå kanal
   - Dette giver distinkte farver for hver bevægelsesretning

4. **Real-time rendering:**
   - Punkter tilføjes synkront med lydafspilning
   - Gamle punkter falder gradvist fra over 3 sekunder
   - Farven afspejler hvilken retning lyden bevæger sig i rummet

## Teknologi

- **Pygame:** Vindues- og event-håndtering
- **PyOpenGL:** 3D-rendering
- **Librosa:** Lydanalyse og feature extraction
- **sounddevice:** Lydafspilning
- **NumPy:** Numerisk beregning
# Sounds-in-3-dimensional-spaces-based-on-frequency-
