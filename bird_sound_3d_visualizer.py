import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import librosa
import sounddevice as sd
import time
import os
import glob
from collections import deque

class BirdSound3DVisualizer:
    def __init__(self, audio_files):
        # Gem alle tilgængelige lydfiler
        self.audio_files = sorted(audio_files)
        self.current_file_index = 0

        # Pygame og OpenGL setup
        pygame.init()
        self.display = (1200, 800)
        pygame.display.set_mode(self.display, DOUBLEBUF | OPENGL)
        pygame.display.set_caption("3D Fuglelyd Visualisering")

        # 3D perspektiv setup
        gluPerspective(45, (self.display[0] / self.display[1]), 0.1, 50.0)
        glTranslatef(0.0, 0.0, -15)

        # OpenGL indstillinger
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_LINE_SMOOTH)
        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glLineWidth(2.0)

        # Trace data - punkter med tidsstempler
        self.trace_points = deque(maxlen=10000)  # (x, y, z, timestamp, original_index)
        self.fade_duration = 3.0  # sekunder

        # Kamera rotation og zoom
        self.rotation_x = 0
        self.rotation_y = 0
        self.zoom = -15.0  # Start zoom position

        # Afspilning
        self.start_time = None
        self.is_playing = False
        self.current_index = 0

        # Indlæs første lydfil
        self.load_audio_file(0)

    def load_audio_file(self, file_index):
        """Indlæs og analyser en ny lydfil"""
        if 0 <= file_index < len(self.audio_files):
            # Stop nuværende afspilning
            sd.stop()

            # Nulstil state
            self.current_file_index = file_index
            self.audio_path = self.audio_files[file_index]
            self.trace_points.clear()
            self.current_index = 0
            self.is_playing = False
            self.start_time = None

            # Indlæs og analyser ny lyd
            filename = os.path.basename(self.audio_path)
            print(f"\n{'='*60}")
            print(f"INDLÆSER FIL {file_index + 1}/{len(self.audio_files)}: {filename}")
            print(f"STI: {self.audio_path}")
            print(f"{'='*60}")

            # Load lydfil
            print(f"Loader lydfil fra disk...")
            self.y, self.sr = librosa.load(self.audio_path, sr=22050)
            self.duration = librosa.get_duration(y=self.y, sr=self.sr)

            print(f"✓ Loadet: {len(self.y)} samples, {self.duration:.2f} sek")
            print(f"Analyserer lyd...")
            self.analyze_audio()

            # Opdater vindue titel med fil nummer og navn
            pygame.display.set_caption(f"[{file_index + 1}/{len(self.audio_files)}] {filename}")

            # Start afspilning efter kort pause
            pygame.time.wait(300)
            self.start_playback()

            # Vis tastatur-mapping
            self.print_file_mapping()
        else:
            print(f"\n⚠ Fil {file_index + 1} findes ikke (kun {len(self.audio_files)} filer tilgængelige)")

    def print_file_mapping(self):
        """Vis hvilke taster der mapper til hvilke filer"""
        print(f"\n{'─'*60}")
        print("TASTATUR-MAPPING:")
        print(f"{'─'*60}")
        for i, filepath in enumerate(self.audio_files):
            filename = os.path.basename(filepath)
            current_marker = " ◄ NU AFSPILLES" if i == self.current_file_index else ""
            print(f"  Tast {i+1}: {filename}{current_marker}")
        print(f"{'─'*60}\n")

    def analyze_audio(self):
        """Analyser lyden og extraher frekvens, amplitude og spektral centroid"""
        # Hop length for analyse (ca. 60 fps)
        self.hop_length = 512

        # Beregn STFT (Short-Time Fourier Transform)
        self.stft = np.abs(librosa.stft(self.y, hop_length=self.hop_length))

        # Frekvenser (Z-akse): Dominant frekvens i hvert frame
        # Vi bruger spektral tyngdepunkt som repræsentation
        frequencies = librosa.feature.spectral_centroid(y=self.y, sr=self.sr, hop_length=self.hop_length)[0]
        self.frequencies = frequencies

        # Amplitude (X-akse): RMS energi
        amplitudes = librosa.feature.rms(y=self.y, hop_length=self.hop_length)[0]
        self.amplitudes = amplitudes

        # Spektral centroid (Y-akse): "lyshed" af lyden
        spectral_centroids = librosa.feature.spectral_centroid(y=self.y, sr=self.sr, hop_length=self.hop_length)[0]
        self.spectral_centroids = spectral_centroids

        # Spektral bandwidth (alternativ til Y-akse)
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=self.y, sr=self.sr, hop_length=self.hop_length)[0]
        self.spectral_bandwidth = spectral_bandwidth

        # Normaliser data til visualiserings-range
        self.normalize_data()

        # Beregn timestamps for hvert frame
        self.frame_times = librosa.frames_to_time(
            np.arange(len(self.frequencies)),
            sr=self.sr,
            hop_length=self.hop_length
        )

        print(f"Lydanalyse komplet: {len(self.frequencies)} frames over {self.duration:.2f} sekunder")

    def normalize_data(self):
        """Normaliser data til passende 3D-koordinater"""
        # Z-akse: Frekvens (0-5000 Hz mappet til -3 til 3)
        self.z_coords = (self.frequencies - self.frequencies.min()) / (self.frequencies.max() - self.frequencies.min()) * 6 - 3

        # X-akse: Amplitude (-4 til 4)
        self.x_coords = (self.amplitudes - self.amplitudes.min()) / (self.amplitudes.max() - self.amplitudes.min()) * 8 - 4

        # Y-akse: Spektral bandwidth for mere variation (-3 til 3)
        self.y_coords = (self.spectral_bandwidth - self.spectral_bandwidth.min()) / (self.spectral_bandwidth.max() - self.spectral_bandwidth.min()) * 6 - 3

    def start_playback(self):
        """Start lydafspilning"""
        # Debug: Tjek hvilken fil der afspilles
        filename = os.path.basename(self.audio_path)
        print(f"▶ Starter afspilning: {filename}")
        print(f"   Lyddata størrelse: {len(self.y)} samples")
        print(f"   Varighed: {self.duration:.2f} sekunder")

        sd.play(self.y, self.sr)
        self.start_time = time.time()
        self.is_playing = True

    def get_current_time(self):
        """Få aktuel tid i afspilningen"""
        if self.start_time is None:
            return 0
        return time.time() - self.start_time

    def update_trace(self):
        """Tilføj nye punkter til trace baseret på aktuel tid"""
        if not self.is_playing:
            return

        current_time = self.get_current_time()

        # Tilføj alle frames op til nuværende tid
        while self.current_index < len(self.frame_times) and self.frame_times[self.current_index] <= current_time:
            x = self.x_coords[self.current_index]
            y = self.y_coords[self.current_index]
            z = self.z_coords[self.current_index]

            # Gem både position, timestamp OG original index for farveberegning
            self.trace_points.append((x, y, z, current_time, self.current_index))
            self.current_index += 1

        # Fjern gamle punkter (ældre end fade_duration)
        while self.trace_points and (current_time - self.trace_points[0][3]) > self.fade_duration:
            self.trace_points.popleft()

    def draw_axes(self):
        """Tegn 3D-akser som reference"""
        glBegin(GL_LINES)

        # X-akse (rød)
        glColor4f(1.0, 0.0, 0.0, 0.3)
        glVertex3f(-5, 0, 0)
        glVertex3f(5, 0, 0)

        # Y-akse (grøn)
        glColor4f(0.0, 1.0, 0.0, 0.3)
        glVertex3f(0, -5, 0)
        glVertex3f(0, 5, 0)

        # Z-akse (blå)
        glColor4f(0.0, 0.0, 1.0, 0.3)
        glVertex3f(0, 0, -5)
        glVertex3f(0, 0, 5)

        glEnd()

    def calculate_direction_color(self, index):
        """
        Beregn farve baseret på bevægelsesretning mellem punkter.

        RØD = Bevægelse langs X-akse (amplitude ændring)
        GRØN = Bevægelse langs Y-akse (spektral bandwidth ændring)
        BLÅ = Bevægelse langs Z-akse (frekvens ændring)
        """
        # Hvis dette er det første punkt, brug neutral farve
        if index == 0:
            return (1.0, 1.0, 1.0)

        # Beregn bevægelse fra forrige punkt
        dx = abs(self.x_coords[index] - self.x_coords[index - 1])
        dy = abs(self.y_coords[index] - self.y_coords[index - 1])
        dz = abs(self.z_coords[index] - self.z_coords[index - 1])

        # Undgå division med nul
        total = dx + dy + dz
        if total < 0.001:
            return (1.0, 1.0, 1.0)

        # Normaliser bevægelser til 0-1
        dx_norm = dx / total
        dy_norm = dy / total
        dz_norm = dz / total

        # Map til RGB:
        # R = X-akse bevægelse (amplitude)
        # G = Y-akse bevægelse (spektral bandwidth)
        # B = Z-akse bevægelse (frekvens)
        r = dx_norm
        g = dy_norm
        b = dz_norm

        # Øg intensiteten så farverne er mere synlige
        intensity_boost = 1.5
        r = min(1.0, r * intensity_boost)
        g = min(1.0, g * intensity_boost)
        b = min(1.0, b * intensity_boost)

        return (r, g, b)

    def draw_trace(self):
        """Tegn trace med fade-out effekt, retningsbaserede farver og variabel tykkelse"""
        if len(self.trace_points) < 2:
            return

        current_time = self.get_current_time()

        # Pre-beregn farver for alle punkter baseret på deres index
        point_colors = {}
        for i, point_data in enumerate(self.trace_points):
            x, y, z, timestamp, original_index = point_data
            point_colors[i] = self.calculate_direction_color(original_index)

        # Tegn trace som segmenter med variabel tykkelse
        # Vi tegner hvert segment mellem punkt i og i+1 med sin egen tykkelse
        for i in range(len(self.trace_points) - 1):
            x1, y1, z1, timestamp1, original_index1 = self.trace_points[i]
            x2, y2, z2, timestamp2, original_index2 = self.trace_points[i + 1]

            # Beregn alder for begge punkter
            age1 = current_time - timestamp1
            age2 = current_time - timestamp2

            # Beregn alpha (fade) baseret på alder
            alpha1 = max(0.0, 1.0 - (age1 / self.fade_duration))
            alpha2 = max(0.0, 1.0 - (age2 / self.fade_duration))

            # Beregn tykkelse baseret på alder (nyere = tykkere)
            # Tykkelse fra 1.0 (ældste) til 6.0 (nyeste)
            thickness1 = 1.0 + (alpha1 * 5.0)
            thickness2 = 1.0 + (alpha2 * 5.0)

            # Brug gennemsnitlig tykkelse for dette segment
            avg_thickness = (thickness1 + thickness2) / 2.0
            glLineWidth(avg_thickness)

            # Hent farver
            r1, g1, b1 = point_colors[i]
            r2, g2, b2 = point_colors[i + 1]

            # Øg intensitet for nyere punkter
            intensity1 = 0.5 + (alpha1 * 0.5)
            intensity2 = 0.5 + (alpha2 * 0.5)

            # Tegn linje segment
            glBegin(GL_LINES)
            glColor4f(r1 * intensity1, g1 * intensity1, b1 * intensity1, alpha1 * 0.8)
            glVertex3f(x1, y1, z1)
            glColor4f(r2 * intensity2, g2 * intensity2, b2 * intensity2, alpha2 * 0.8)
            glVertex3f(x2, y2, z2)
            glEnd()

        # Nulstil linjetykkelse til standard
        glLineWidth(2.0)

        # Tegn punkter med variabel størrelse - smooth transition
        # Alle punkter får glow, men med smooth fade baseret på alder
        for i in range(len(self.trace_points)):
            x, y, z, timestamp, original_index = self.trace_points[i]
            age = current_time - timestamp
            alpha = max(0.0, 1.0 - (age / self.fade_duration))

            # Smooth eksponentiel fade for mere naturlig transition
            # Brug power funktion for at gøre fade-out mere gradvis
            smooth_alpha = alpha ** 1.5  # Eksponentiel fade

            # Punkt størrelse med smooth transition (0.5 til 5.0)
            # Mindre range for mere subtil effekt
            point_size = 0.5 + (smooth_alpha * 4.5)

            # Spring punkter over hvis de er for små (optimering)
            if point_size < 0.6:
                continue

            glPointSize(point_size)

            # Brug retningsfarven
            r, g, b = point_colors[i]

            # Smooth glow med eksponentiel fade
            glow = 0.7 + (smooth_alpha * 0.3)

            glBegin(GL_POINTS)
            glColor4f(r * glow, g * glow, b * glow, smooth_alpha * 0.9)
            glVertex3f(x, y, z)
            glEnd()

    def draw_info_text(self):
        """Vis information på skærmen"""
        # Dette kræver pygame font rendering - implementeres senere hvis nødvendigt
        pass

    def run(self):
        """Hovedloop for visualiseringen"""
        clock = pygame.time.Clock()

        # Start afspilning efter kort pause
        pygame.time.wait(500)
        self.start_playback()

        running = True
        mouse_down = False
        last_mouse_pos = None

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        # Restart nuværende fil
                        sd.stop()
                        self.current_index = 0
                        self.trace_points.clear()
                        pygame.time.wait(500)
                        self.start_playback()

                    # Filvalg med taster 1-9
                    elif event.key == pygame.K_1:
                        print("\n[DEBUG] Tast 1 trykket - loader fil 0")
                        self.load_audio_file(0)
                    elif event.key == pygame.K_2:
                        print("\n[DEBUG] Tast 2 trykket - loader fil 1")
                        self.load_audio_file(1)
                    elif event.key == pygame.K_3:
                        print("\n[DEBUG] Tast 3 trykket - loader fil 2")
                        self.load_audio_file(2)
                    elif event.key == pygame.K_4:
                        print("\n[DEBUG] Tast 4 trykket - loader fil 3")
                        self.load_audio_file(3)
                    elif event.key == pygame.K_5:
                        print("\n[DEBUG] Tast 5 trykket - loader fil 4")
                        self.load_audio_file(4)
                    elif event.key == pygame.K_6:
                        print("\n[DEBUG] Tast 6 trykket - loader fil 5")
                        self.load_audio_file(5)
                    elif event.key == pygame.K_7:
                        print("\n[DEBUG] Tast 7 trykket - loader fil 6")
                        self.load_audio_file(6)
                    elif event.key == pygame.K_8:
                        print("\n[DEBUG] Tast 8 trykket - loader fil 7")
                        self.load_audio_file(7)
                    elif event.key == pygame.K_9:
                        print("\n[DEBUG] Tast 9 trykket - loader fil 8")
                        self.load_audio_file(8)

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Venstre museklik
                        mouse_down = True
                        last_mouse_pos = pygame.mouse.get_pos()

                    # Scroll op (zoom ind)
                    elif event.button == 4:
                        self.zoom += 1.0
                        # Begræns zoom (ikke for tæt på)
                        self.zoom = min(self.zoom, -2.0)
                        print(f"Zoom ind: {self.zoom:.1f}")

                    # Scroll ned (zoom ud)
                    elif event.button == 5:
                        self.zoom -= 1.0
                        # Begræns zoom (ikke for langt væk)
                        self.zoom = max(self.zoom, -50.0)
                        print(f"Zoom ud: {self.zoom:.1f}")

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        mouse_down = False

                elif event.type == pygame.MOUSEMOTION:
                    if mouse_down and last_mouse_pos:
                        current_pos = pygame.mouse.get_pos()
                        dx = current_pos[0] - last_mouse_pos[0]
                        dy = current_pos[1] - last_mouse_pos[1]

                        self.rotation_y += dx * 0.5
                        self.rotation_x += dy * 0.5

                        last_mouse_pos = current_pos

            # Opdater trace
            self.update_trace()

            # Ryd skærm
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

            # Anvend zoom og rotation
            glPushMatrix()
            glTranslatef(0.0, 0.0, self.zoom + 15.0)  # +15 fordi initial er -15
            glRotatef(self.rotation_x, 1, 0, 0)
            glRotatef(self.rotation_y, 0, 1, 0)

            # Tegn akser
            self.draw_axes()

            # Tegn trace
            self.draw_trace()

            glPopMatrix()

            # Opdater display
            pygame.display.flip()
            clock.tick(60)  # 60 FPS

            # Marker afspilning som færdig (men fortsæt visualisering)
            if self.is_playing and self.get_current_time() > self.duration + self.fade_duration:
                if self.is_playing:  # Kun print første gang
                    print(f"✓ {os.path.basename(self.audio_path)} afsluttet")
                    print("  Tryk 1-3 for at vælge ny sang, eller ESC for at afslutte")
                self.is_playing = False

        # Cleanup
        sd.stop()
        pygame.quit()

def get_audio_files():
    """Find alle lydfiler i lyd/ mappen"""
    audio_extensions = ['*.wav', '*.mp3', '*.flac', '*.ogg', '*.m4a']
    audio_files = []

    for ext in audio_extensions:
        audio_files.extend(glob.glob(os.path.join('lyd', ext)))

    return sorted(audio_files)

def select_audio_file():
    """Lad brugeren vælge en lydfil fra listen"""
    audio_files = get_audio_files()

    if not audio_files:
        print("\n" + "="*50)
        print("FEJL: INGEN LYDFILER FUNDET")
        print("="*50)
        print("\nIngen lydfiler fundet i 'lyd/' mappen.")
        print("Understøttede formater: .wav, .mp3, .flac, .ogg, .m4a")
        print("\nPlacer venligst dine lydfiler i 'lyd/' mappen og prøv igen.")
        print("="*50)
        input("\nTryk ENTER for at afslutte...")
        return None

    print("\n" + "="*50)
    print("FILVALG")
    print("="*50)
    print("\nTilgængelige lydfiler:")
    print("-"*50)

    for i, file in enumerate(audio_files, 1):
        filename = os.path.basename(file)
        filesize = os.path.getsize(file) / 1024  # KB
        print(f"  {i}. {filename} ({filesize:.1f} KB)")

    print("-"*50)

    while True:
        try:
            choice = input(f"\nVælg fil (1-{len(audio_files)}) eller 'q' for at afslutte: ").strip()

            if choice.lower() in ['q', 'quit', 'exit']:
                return None

            choice_num = int(choice)
            if 1 <= choice_num <= len(audio_files):
                selected_file = audio_files[choice_num - 1]
                print(f"\n✓ Valgt: {os.path.basename(selected_file)}")
                return selected_file
            else:
                print(f"⚠ Indtast venligst et tal mellem 1 og {len(audio_files)}")
        except ValueError:
            print("⚠ Ugyldig indtastning. Indtast et tal eller 'q'")
        except KeyboardInterrupt:
            print("\n\nAfbrudt af bruger")
            return None

def main():
    print("\n" + "="*60)
    print("3D FUGLELYD VISUALISERING - IN-APP FILVALG")
    print("="*60)
    print("\nFARVESYSTEM:")
    print("-"*60)
    print("- RØD:   Amplitude ændres (X-akse)")
    print("- GRØN:  Spektral bandwidth ændres (Y-akse)")
    print("- BLÅ:   Frekvens ændres (Z-akse)")
    print("- BLANDET: Bevægelse i flere retninger")
    print("="*60)
    print("\n⚠ VIGTIGT: ALLE KONTROLLER SKAL BRUGES I PYGAME VINDUET!")
    print("="*60)
    print("\nKONTROLLER (BRUG I PYGAME VINDUET):")
    print("-"*60)
    print("- Tast 1-9: Skift mellem lydfiler direkte")
    print("- Træk med musen: Roter kameraet")
    print("- Scroll hjul: Zoom ind/ud")
    print("- SPACE: Genstart nuværende fil")
    print("- ESC: Afslut program")
    print("="*60 + "\n")

    # Hent alle lydfiler
    audio_files = get_audio_files()

    if not audio_files:
        print("FEJL: Ingen lydfiler fundet i 'lyd/' mappen.")
        print("Understøttede formater: .wav, .mp3, .flac, .ogg, .m4a")
        return

    # Vis tilgængelige filer
    print("TILGÆNGELIGE FILER:")
    print("-"*60)
    for i, file in enumerate(audio_files, 1):
        filename = os.path.basename(file)
        filesize = os.path.getsize(file) / 1024
        print(f"  Tast {i}: {filename} ({filesize:.1f} KB)")
    print("-"*60)
    print(f"\n⚠  HUSK: Klik på Pygame vinduet først, SÅ tryk tast 1-{len(audio_files)}")
    print(f"   Tasterne virker KUN når Pygame vinduet er aktivt!\n")

    try:
        input("Tryk ENTER for at åbne visualisering...")

        # Opret visualizer med alle filer
        visualizer = BirdSound3DVisualizer(audio_files)
        visualizer.run()

        print("\n" + "="*50)
        print("Programmet afsluttes. Farvel!")
        print("="*50)

    except FileNotFoundError as e:
        print(f"\nFejl: Kunne ikke finde lydfil: {e}")

    except Exception as e:
        print(f"\nFejl: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
