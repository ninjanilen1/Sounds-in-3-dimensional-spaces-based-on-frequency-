# KODE FLOW - Hvordan visualiseringen virker

## Data struktur gennem systemet

### 1. INDLÆSNING (analyze_audio)
```
Lydfil → librosa.load()
↓
self.y (lyddata array)
self.sr (sample rate: 22050 Hz)
```

### 2. FEATURE EXTRACTION
```
STFT (Short-Time Fourier Transform)
↓
Beregn tre features:
- frequencies: spektral_centroid → Z-akse (frekvens)
- amplitudes: RMS energy → X-akse (lydstyrke)
- spectral_bandwidth → Y-akse (frekvens-spredning)
```

### 3. NORMALISERING
```
self.frequencies → self.z_coords (range: -3 til 3)
self.amplitudes → self.x_coords (range: -4 til 4)
self.spectral_bandwidth → self.y_coords (range: -3 til 3)

Antal punkter: typisk ~1000-5000 afhængig af lydens længde
Hvert punkt har en frame_time (sekund i lyden)
```

### 4. REAL-TIME AFSPILNING
```
update_trace() kaldes 60 gange i sekundet:

  current_time = tid siden start

  FOR hver frame hvor frame_time <= current_time:
    Hent (x, y, z) koordinater
    Gem i trace_points: (x, y, z, current_time, original_index)
    ↑                                              ↑
    3D position                                    Index i dataset (for farve)
```

### 5. FARVEBEREGNING (calculate_direction_color)
```
For punkt ved index i:

  dx = |x_coords[i] - x_coords[i-1]|  (amplitude ændring)
  dy = |y_coords[i] - y_coords[i-1]|  (bandwidth ændring)
  dz = |z_coords[i] - z_coords[i-1]|  (frekvens ændring)

  Normaliser til total = dx + dy + dz

  RGB farve:
    R = dx / total * 1.5  (Rød for X-bevægelse)
    G = dy / total * 1.5  (Grøn for Y-bevægelse)
    B = dz / total * 1.5  (Blå for Z-bevægelse)
```

### 6. RENDERING (draw_trace)
```
FOR hvert punkt i trace_points:

  1. Beregn alder = current_time - timestamp
  2. Beregn alpha (fade) = 1.0 - (alder / 3.0)
  3. Hent farve fra calculate_direction_color(original_index)
  4. Tegn punkt med farve * alpha

  Ældre punkter (>3 sek) fjernes automatisk
```

## Vigtige detaljer

### trace_points struktur:
```python
trace_points = deque([
  (x, y, z, timestamp, original_index),
  (x, y, z, timestamp, original_index),
  ...
])
```

Hvor:
- `x, y, z`: 3D koordinater (float)
- `timestamp`: Absolut tid (sekunder siden start)
- `original_index`: Index i self.x_coords/y_coords/z_coords arrays

### Hvorfor original_index er nødvendig:
Før fix:
- trace_points gemte kun (x, y, z, timestamp)
- draw_trace prøvede at finde index ved at matche timestamp med frame_times
- Dette fejlede fordi timestamp er "current_time" ikke "frame_time"
- Resultat: Alle punkter fik farve fra index 0 (hvid)

Efter fix:
- trace_points gemmer også original_index
- draw_trace bruger direkte original_index til farveberegning
- Resultat: Korrekte farver baseret på faktisk bevægelse

### Fade-out mekanik:
```
Punkt alder:    0s      1s      2s      3s
Alpha:        1.0     0.66    0.33    0.0
Intensitet:   1.0     0.83    0.67    0.5
Synlighed:    ████    ███▓    ██▒░    ░
```

### Frame timing:
```
Audio rate: 22050 Hz
Hop length: 512 samples
Frame rate: 22050 / 512 ≈ 43 frames/sekund

En 5 sekunders lyd → ~215 frames
En 60 sekunders lyd → ~2580 frames
```

## Potentielle problemer

### 1. Alle farver er hvide
**Årsag:** Lyden har meget lidt variation
**Løsning:** Prøv med en mere dynamisk lydfil

### 2. Ingen punkter vises
**Årsag:** current_index opdateres ikke (is_playing = False)
**Løsning:** Check at start_playback() kaldes

### 3. Punkter hopper rundt
**Årsag:** Data er ikke normaliseret korrekt
**Løsning:** Check normalize_data() output ranges

### 4. Lyd og visuals er ikke synkroniseret
**Årsag:** sounddevice afspilning og time.time() kan drifte
**Nuværende løsning:** Acceptabel forsinkelse (<100ms)
**Bedre løsning:** Brug sounddevice callback for timing

## Test dataflow:

Du kan tilføje debug prints:
```python
# I update_trace():
print(f"Current time: {current_time:.2f}, Index: {self.current_index}")

# I calculate_direction_color():
print(f"Index {index}: dx={dx:.3f} dy={dy:.3f} dz={dz:.3f} → R={r:.2f} G={g:.2f} B={b:.2f}")

# I draw_trace():
print(f"Drawing {len(self.trace_points)} points")
```
