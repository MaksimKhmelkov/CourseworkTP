"""
Melody generation with genre-specific strategies.
"""

import random
from typing import List, Dict, Tuple
from generator.presets import InstrumentType
# Use SystemRandom for guaranteed different melodies
_rng = random.SystemRandom()

class Note:
    def __init__(self, frequency: float, duration_sec: float,
                 instrument: InstrumentType, velocity: float = 0.8):
        self.frequency = frequency
        self.duration_sec = duration_sec
        self.instrument = instrument
        self.velocity = velocity

    def __repr__(self):
        return (f"Note(freq={self.frequency:.2f}Hz, dur={self.duration_sec:.2f}s, "
                f"inst={self.instrument.value}, vel={self.velocity:.2f})")


class MelodyGenerator:
    """
    Generates a full musical piece with 3 tracks:
      - lead (melody)
      - bass (harmony support)
      - drums (rhythm)
    """

    SCALES = {
        "major": [0, 2, 4, 5, 7, 9, 11],
        "minor": [0, 2, 3, 5, 7, 8, 10],
    }

    def __init__(self, genre: Dict):
        self.genre = genre
        self.bpm = genre["bpm"]
        self.base_freq = genre["base_freq"]
        self.scale_type = genre["scale"]
        self.scale_intervals = self.SCALES[self.scale_type]
        self.beat_duration = 60.0 / self.bpm

        self.lead_instrument = genre["lead"]
        self.bass_instrument = genre["bass"]
        self.drums = genre["drums"]

        self.note_duration_range = genre["note_duration_range"]
        self.step_probability = genre["step_probability"]
        self.octave_range = genre["octave_range"]
        self.complexity = genre["complexity"]

        all_progressions = [
        [0, 9, 2, 7],
        [0, 8, 3, 7],
        [0, 5, 7, 3],
        [0, 10, 5, 7],
        [0, 3, 7, 10],
        [0, 7, 5, 3],
        ]
        self.lofi_prog1 = _rng.choice(all_progressions)
        self.lofi_prog2 = _rng.choice(all_progressions)
        while self.lofi_prog2 == self.lofi_prog1:
            self.lofi_prog2 = _rng.choice(all_progressions)

    def _get_frequency(self, semitones: int) -> float:
        return self.base_freq * (2 ** (semitones / 12))

    def _next_scale_semitone(self, current: int) -> int:
        """Stepwise motion with occasional jumps."""
        if _rng.random() < self.step_probability:
            direction = _rng.choice([-1, 1])
            octave = current // 12
            in_octave = current % 12
            try:
                idx = self.scale_intervals.index(in_octave)
            except ValueError:
                idx = 0
            new_idx = (idx + direction) % len(self.scale_intervals)
            if new_idx == 0 and direction == 1:
                octave += 1
            elif new_idx == len(self.scale_intervals) - 1 and direction == -1:
                octave -= 1
            return self.scale_intervals[new_idx] + octave * 12
        else:
            interval = _rng.choice(self.scale_intervals)
            octave = _rng.randint(0, self.octave_range)
            return interval + octave * 12

    def _random_duration(self) -> float:
        base = _rng.uniform(*self.note_duration_range)
        if _rng.random() < 0.15:
            return 0.0
        return base * self.beat_duration

    def generate_lead(self, target_duration: float) -> List[Note]:
        """Generate lead — different strategy per genre."""
        if self.genre["name"] == "Rock":
            return self._generate_rock_riff(target_duration)
        else:
            return self._generate_melodic_lead(target_duration)

    def _generate_rock_riff(self, target_duration: float) -> List[Note]:
        """Rock riff: multiple patterns with random variations."""
        notes = []
        total = 0.0

        # Multiple riff patterns (semitone offsets from base_freq)
        riff_patterns = [
            [0, 0, 3, 0, 5, 3, 0, None],          # Classic rock
            [0, 0, 0, 3, 5, 5, 3, 0],              # Palm-muted chug
            [0, 3, 5, 3, 0, 5, 3, 0],              # Ascending-descending
            [0, 0, 5, 5, 3, 3, 0, 0],              # Power chord progression
            [0, 2, 0, 3, 5, 3, 2, 0],              # Bluesy rock
            [0, 0, 0, 0, 5, 5, 5, 5],              # Simple power
            [0, 3, 0, 5, 0, 3, 0, 7],              # Jumping intervals
        ]
    
        # Rhythm variations (durations in beats)
        rhythm_patterns = [
            [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5],  # All 8th notes
            [1.0, 0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5],  # Mixed
            [0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5, 0.5],  # Syncopated
            [1.0, 1.0, 0.5, 0.5, 1.0, 1.0, 0.5, 0.5],  # Heavy
            [0.5, 0.5, 0.5, 0.5, 1.0, 1.0, 0.5, 0.5],  # Build-up
        ]

        # Pick random pattern and rhythm for this run
        base_pattern = _rng.choice(riff_patterns)
        base_rhythm = _rng.choice(rhythm_patterns)
    
        # Random transpose offset for variety
        transpose_offsets = [0, 0, 0, 5, -2, 7, -5]  # Mostly no transpose, sometimes up/down
        current_transpose = 0

        variation_count = 0
        while total < target_duration:
            # Every 4 repetitions, change pattern or rhythm
            if variation_count % 4 == 0 and variation_count > 0:
                if _rng.random() < 0.5:
                    base_pattern = _rng.choice(riff_patterns)
                if _rng.random() < 0.5:
                    base_rhythm = _rng.choice(rhythm_patterns)
                current_transpose = _rng.choice(transpose_offsets)

            # Play the pattern with current rhythm
            for i, semitones in enumerate(base_pattern):
                if total >= target_duration:
                    break

                if semitones is None:
                    # Rest
                    duration = base_rhythm[i] * self.beat_duration
                    notes.append(Note(0, duration, InstrumentType.REST, 0))
                    total += duration
                    continue

                # Apply transpose
                final_semitones = semitones + current_transpose
                freq = self._get_frequency(final_semitones)
            
                # Keep in guitar range
                while freq < 80:
                    freq *= 2
                while freq > 400:
                    freq /= 2

                # Duration with slight human variation
                duration = base_rhythm[i] * self.beat_duration * _rng.uniform(0.95, 1.05)
            
                # Velocity: accent on beats 1 and 3
                velocity = 0.95 if (i % 4 in [0, 2]) else 0.75
                velocity += _rng.uniform(-0.05, 0.05)  # Human variation
                velocity = max(0.6, min(1.0, velocity))

                notes.append(Note(freq, duration, self.lead_instrument, velocity))
                total += duration

            variation_count += 1

        return notes

    def _generate_melodic_lead(self, target_duration: float) -> List[Note]:
        """Calm/Lo-Fi: structured melodic lead with real variation."""
        notes = []
        current_semitones = 0
        total = 0.0

        if self.genre["name"] == "Lo-Fi":
            # === LO-FI: multiple progressions, varied rhythm, phrase structure ===
        
            # Pick 2 progressions to alternate between (adds variety)
            progressions = [
            [0, 9, 2, 7],       # I - vi - ii - V
            [0, 8, 3, 7],       # i - VI - III - V
            [0, 5, 7, 3],       # i - iv - v - III
            [0, 10, 5, 7],      # i - VII - iv - v
            [0, 3, 7, 10],      # i - III - V - VII (ascending)
            [0, 7, 5, 3],       # i - V - iv - III (descending)
            ]
            prog1 = self.lofi_prog1
            prog2 = self.lofi_prog2
        
            # Rhythm patterns: how many notes per bar (not always 4!)
            rhythm_patterns = [
                [1, 1, 1, 1],       # quarter notes
                [2, 1, 1],          # half + quarters
                [1, 1, 2],          # quarters + half
                [3, 1],             # dotted half + quarter
                [1, 2, 1],          # syncopation
                [2, 2],             # half notes
                [1, 1, 1, 0.5, 0.5],  # with pickup
            ]
        
            # Chord intervals (major 7th for jazzy feel)
            chord_intervals = [0, 4, 7, 11]
        
            bar_count = 0
            while total < target_duration:
                # Alternate between two progressions every 2 bars
                if bar_count % 4 < 2:
                    chord_progression = prog1
                else:
                    chord_progression = prog2
            
                chord_root = chord_progression[bar_count % 4]
            
                # Pick a random rhythm for this bar
                rhythm = _rng.choice(rhythm_patterns)
            
                # Pick arpeggio direction
                if _rng.random() < 0.3:
                    # Ascending
                    order = [0, 1, 2, 3]
                elif _rng.random() < 0.3:
                    # Descending
                    order = [3, 2, 1, 0]
                else:
                    # Random
                    order = [0, 1, 2, 3]
                    _rng.shuffle(order)
            
                # Generate notes for this bar
                for beat_idx, beat_len in enumerate(rhythm):
                    if total >= target_duration:
                        break
                
                    # Pick chord tone (cycle through order)
                    tone_idx = order[beat_idx % len(order)]
                    semitones = chord_root + chord_intervals[tone_idx]
                
                    # Occasional octave jump
                    if _rng.random() < 0.15:
                        semitones += 12
                    elif _rng.random() < 0.1:
                        semitones -= 12
                
                    freq = self._get_frequency(semitones)
                    while freq < 200:
                        freq *= 2
                    while freq > 900:
                        freq /= 2
                
                # Velocity with human variation
                    base_velocity = 0.65
                    if beat_idx == 0:
                        base_velocity += 0.15  # accent on downbeat
                    velocity = base_velocity + _rng.uniform(-0.1, 0.1)
                    velocity = max(0.4, min(0.9, velocity))
                
                    # Duration with swing feel
                    swing_offset = 0.0
                    if beat_idx % 2 == 1:
                        swing_offset = self.beat_duration * 0.1  # delay off-beats
                
                    duration = self.beat_duration * beat_len * _rng.uniform(0.85, 0.95)
                
                    # Sometimes add a passing tone (non-chord tone) for movement
                    if _rng.random() < 0.2 and beat_idx > 0:
                        semitones += _rng.choice([-1, 1])
                        freq = self._get_frequency(semitones)
                
                    notes.append(Note(freq, duration, self.lead_instrument, velocity))
                    total += duration + swing_offset
            
                # Add a rest between phrases (every 4 bars)
                if bar_count % 4 == 3 and total < target_duration - self.beat_duration:
                    rest_len = self.beat_duration * _rng.uniform(1.0, 2.0)
                    notes.append(Note(0, rest_len, InstrumentType.REST, 0))
                    total += rest_len
            
                bar_count += 1
        
            # === Outro: resolve to tonic with long note ===
            if total < target_duration:
                final_freq = self._get_frequency(0)
                while final_freq < 200:
                    final_freq *= 2
                notes.append(Note(final_freq, self.beat_duration * 3, self.lead_instrument, 0.7))
                total += self.beat_duration * 3
            
        else:
            # === CALM: stepwise motion with breathing ===
            phrase_length = _rng.randint(3, 6)  # vary phrase length
            notes_in_phrase = 0
        
            while total < target_duration:
                current_semitones = self._next_scale_semitone(current_semitones)
                if current_semitones > 24:
                    current_semitones -= 12
                if current_semitones < -12:
                    current_semitones += 12

                duration = self._random_duration()
                if duration == 0.0:
                    notes.append(Note(0, self.beat_duration * 0.5, InstrumentType.REST, 0))
                    total += self.beat_duration * 0.5
                    notes_in_phrase = 0
                    continue

                freq = self._get_frequency(current_semitones)
                velocity = _rng.uniform(0.4, 0.7)
                notes.append(Note(freq, duration, self.lead_instrument, velocity))
                total += duration
                notes_in_phrase += 1
            
                # Add a longer rest at end of phrase
                if notes_in_phrase >= phrase_length:
                    if total < target_duration - self.beat_duration * 2:
                        rest_len = self.beat_duration * _rng.uniform(1.5, 3.0)
                        notes.append(Note(0, rest_len, InstrumentType.REST, 0))
                        total += rest_len
                    notes_in_phrase = 0
                    phrase_length = _rng.randint(3, 6)

        return notes

    def generate_bass(self, target_duration: float) -> List[Note]:
        """Bass follows the chord progression."""
        notes = []
        total = 0.0

        if self.genre["name"] == "Rock":
            # Bass follows the riff with variations
            bass_patterns = [
                [0, 0, 3, 0, 5, 3, 0, None],
                [0, 0, 0, 3, 5, 5, 3, 0],
                [0, 0, 5, 5, 3, 3, 0, 0],
                [0, 3, 5, 3, 0, 5, 3, 0],
            ]
    
            bass_pattern = _rng.choice(bass_patterns)
            note_duration = self.beat_duration * 0.5
            beat_count = 0

            while total < target_duration:
                for semitones in bass_pattern:
                    if total >= target_duration:
                        break
                    if semitones is None or beat_count % 2 != 0:
                        total += note_duration
                        beat_count += 1
                        continue

                    freq = self._get_frequency(semitones - 12)
                    while freq < 40:
                        freq *= 2
                    while freq > 120:
                        freq /= 2

                    notes.append(Note(freq, note_duration * 2, self.bass_instrument, 0.8))
                    total += note_duration * 2
                    beat_count += 1

        elif self.genre["name"] == "Lo-Fi":
            # Bass follows same progressions as lead
            progressions = [
                [0, 9, 2, 7],
                [0, 8, 3, 7],
                [0, 5, 7, 3],
                [0, 10, 5, 7],
                [0, 3, 7, 10],
                [0, 7, 5, 3],
            ]
            prog1 = self.lofi_prog1
            prog2 = self.lofi_prog2
        
            bar_count = 0
            while total < target_duration:
                if bar_count % 4 < 2:
                    chord_progression = prog1
                else:
                    chord_progression = prog2
            
                chord_root = chord_progression[bar_count % 4]
            
                # Bass: root on beat 1, fifth on beat 3
                freq_root = self._get_frequency(chord_root - 12)
                while freq_root < 40:
                    freq_root *= 2
                while freq_root > 120:
                    freq_root /= 2
            
                notes.append(Note(freq_root, self.beat_duration * 2, self.bass_instrument, 0.7))
                total += self.beat_duration * 2
            
                if total < target_duration:
                    freq_fifth = self._get_frequency(chord_root + 7 - 12)
                    while freq_fifth < 40:
                        freq_fifth *= 2
                    while freq_fifth > 120:
                        freq_fifth /= 2
                
                    notes.append(Note(freq_fifth, self.beat_duration * 2, self.bass_instrument, 0.6))
                    total += self.beat_duration * 2
            
                bar_count += 1
        else:
            # Calm: simple root progression
            progression = [0, 5, 7, 0]
            step_idx = 0
            while total < target_duration:
                semitones = progression[step_idx % len(progression)] - 12
                freq = self._get_frequency(semitones)
                duration = self.beat_duration * 2
                notes.append(Note(freq, duration, self.bass_instrument, 0.7))
                total += duration
                step_idx += 1

        return notes

    def generate_drums(self, target_duration: float) -> List[Tuple[float, InstrumentType]]:
        """Generate drum pattern."""
        events = []
        total = 0.0
        beat = self.beat_duration

        while total < target_duration:
            if InstrumentType.KICK in self.drums:
                events.append((total, InstrumentType.KICK))
                if beat * 2 < target_duration - total:
                    events.append((total + beat * 2, InstrumentType.KICK))

            if InstrumentType.SNARE in self.drums:
                events.append((total + beat, InstrumentType.SNARE))
                events.append((total + beat * 3, InstrumentType.SNARE))

            if InstrumentType.Hihat in self.drums:
                for i in range(4):
                    events.append((total + beat * i * 0.5, InstrumentType.Hihat))

            total += beat * 4

        return events

    def generate_melody(self, target_duration_sec: float = 20.0) -> Dict[str, list]:
        """Returns a dict with three tracks."""
        lead = self.generate_lead(target_duration_sec)
        bass = self.generate_bass(target_duration_sec)
        drums = self.generate_drums(target_duration_sec)

        result = {"lead": lead, "bass": bass, "drums": drums}

        if self.genre.get("vinyl_crackle"):
            result["vinyl_crackle"] = True

        return result

    def get_melody_info(self, tracks: Dict) -> Dict:
        lead_dur = sum(n.duration_sec for n in tracks["lead"])
        return {
            "total_duration_sec": lead_dur,
            "lead_notes": len(tracks["lead"]),
            "bass_notes": len(tracks["bass"]),
            "drum_events": len(tracks["drums"]),
            "scale": self.scale_type,
            "bpm": self.bpm
        }