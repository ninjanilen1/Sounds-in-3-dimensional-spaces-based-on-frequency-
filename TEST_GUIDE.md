# TEST GUIDE - 3D Fuglelyd Visualisering

## Sådan tester du scriptet

### 1. Forberedelse
Sørg for du har `mitmiljo` environment aktiveret:
```bash
conda activate mitmiljo
```

### 2. Placér lydfiler
Du skal have mindst én lydfil i `lyd/` mappen:
```bash
# Eksempel:
cp /sti/til/din/lyd.wav lyd/
```

### 3. Start scriptet
```bash
python bird_sound_3d_visualizer.py
```

## Hvad du skal se

### Opstart-skærm:
```
==================================================
3D FUGLELYD VISUALISERING - MULTI-FIL INTERFACE
==================================================

FARVESYSTEM:
- RØD:   Amplitude ændres (X-akse)
- GRØN:  Spektral bandwidth ændres (Y-akse)
- BLÅ:   Frekvens ændres (Z-akse)
...
```

### Filvalg:
```
==================================================
FILVALG
==================================================

Tilgængelige lydfiler:
--------------------------------------------------
  1. din_lyd.wav (245.3 KB)
--------------------------------------------------

Vælg fil (1-1) eller 'q' for at afslutte:
```

### Efter valg:
```
Indlæser og analyserer lyd...
Lydanalyse komplet: 1234 frames over 5.67 sekunder

Klar til at visualisere: din_lyd.wav
Tryk ENTER for at starte visualiseringen...
```

### Visualisering åbner:
- Et PyGame vindue med sort baggrund
- 3D-akser (rød X, grøn Y, blå Z)
- En farvet linje der udvikler sig mens lyden spiller
- Farver ændres baseret på bevægelse i 3D-rummet

## Mulige problemer og løsninger

### Problem: "No module named 'pygame'"
**Løsning:** Du har ikke aktiveret `mitmiljo` environment
```bash
conda activate mitmiljo
python bird_sound_3d_visualizer.py
```

### Problem: "Ingen lydfiler fundet"
**Løsning:** Ingen filer i `lyd/` mappen
```bash
ls lyd/  # Tjek om der er filer
cp din_lyd.wav lyd/  # Kopier en fil derind
```

### Problem: Vinduen åbner men ingen lyd
**Mulig årsag:** sounddevice har problemer
**Test:**
```python
python -c "import sounddevice as sd; print(sd.query_devices())"
```

### Problem: Kun hvide farver vises
**Dette skulle være fixet** - Hvis det stadig sker:
- Lyden har måske meget lidt variation
- Prøv med en anden lydfil med mere dynamik

### Problem: Scriptet crasher ved start
**Kontroller:**
1. Er alle pakker installeret? `pip install -r requirements.txt`
2. Er Python 3.8+? `python --version`
3. Se fejlmeddelelsen - hvad siger den?

## Forventet opførsel

### Farver:
- **Mest RØD:** Når amplitude (lydstyrke) ændres hurtigt
- **Mest GRØN:** Når spektral bandwidth ændres
- **Mest BLÅ:** Når frekvens ændres
- **BLANDINGER:** Når flere parametre ændres samtidig
- **HVID:** Ved første punkter eller når ingen bevægelse sker

### Kontroller:
- **Mus træk:** Roter 3D-rummet
- **SPACE:** Genstart visualisering
- **ESC:** Tilbage til filvalg
- **'q' i filvalg:** Afslut program

## Debug information

Hvis du har problemer, kør dette for at se om alle moduler virker:
```bash
python -c "
import sys
print('Python:', sys.version)
import pygame; print('pygame:', pygame.__version__)
import librosa; print('librosa:', librosa.__version__)
import sounddevice as sd; print('sounddevice:', sd.__version__)
import numpy as np; print('numpy:', np.__version__)
from OpenGL.GL import *; print('PyOpenGL: OK')
print('\nAlle moduler loaded korrekt!')
"
```
