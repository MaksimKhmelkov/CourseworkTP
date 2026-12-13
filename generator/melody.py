"""
Melody generation with genre-specific strategies.
"""

import random
from typing import List, Dict, Tuple
from generator.presets import InstrumentType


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

    def _get_frequency(self, semitones: int) -> float:
        return self.base_freq * (2 ** (semitones / 12))

    def _next_scale_semitone(self, current: int) -> int:
        """Stepwise motion with occasional jumps."""
        if random.random() < self.step_probability:
            direction = random.choice([-1, 1])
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
            interval = random.choice(self.scale_intervals)
            octave = random.randint(0, self.octave_range)
            return interval + octave * 12

    def _random_duration(self) -> float:
        base = random.uniform(*self.note_duration_range)
        if random.random() < 0.15:
            return 0.0
        return base * self.beat_duration

    def generate_lead(self, target_duration: float) -> List[Note]:
        """Generate lead — different strategy per genre."""
        if self.genre["name"] == "Rock":
            return self._generate_rock_riff(target_duration)
        else:
            return self._generate_melodic_lead(target_duration)

    def _generate_rock_riff(self, target_duration: float) -> List[Note]:
        """Rock riff: repeating power chord pattern with palm-muting."""
        notes = []
        total = 0.0

        riff_pattern = [0, 0, 3, 0, 5, 3, 0, None]
        note_duration = self.beat_duration * 0.5

        variation_count = 0
        while total < target_duration:
            for semitones in riff_pattern:
                if total >= target_duration:
                    break

                if semitones is None:
                    notes.append(Note(0, note_duration, InstrumentType.REST, 0))
                    total += note_duration
                    continue

                offset = 0
                if variation_count % 4 == 3:
                    offset = 5
                elif variation_count % 4 == 1:
                    offset = -2

                freq = self._get_frequency(semitones + offset)
                while freq < 80:
                    freq *= 2
                while freq > 400:
                    freq /= 2

                velocity = 0.95 if (len(notes) % 4 in [0, 2]) else 0.75

                notes.append(Note(freq, note_duration, self.lead_instrument, velocity))
                total += note_duration

            variation_count += 1

        return notes

    def _generate_melodic_lead(self, target_duration: float) -> List[Note]:
        """Calm/Lo-Fi: structured melodic lead."""
        notes = []
        current_semitones = 0
        total = 0.0

        if self.genre["name"] == "Lo-Fi":
            # Lo-Fi: chord stabs with arpeggios
            # Progression: i - VI - III - VII (in minor)
            chord_progression = [0, 8, 3, 10]
            chord_duration = self.beat_duration * 4  # 1 bar per chord

            chord_idx = 0
            while total < target_duration:
                chord_root = chord_progression[chord_idx % len(chord_progression)]

                # Play 4 arpeggio notes per bar (quarter notes)
                # Chord tones: root, minor 3rd, 5th, 7th (adds "jazzy" feel)
                chord_intervals = [0, 3, 7, 10]  # minor 7th chord

                for i in range(4):
                    if total >= target_duration:
                        break

                semitones = chord_root + chord_intervals[i]
                # Add octave variation for interest
                if i == 3:
                    semitones += 12

                # Keep in pleasant range (220-880 Hz for Rhodes)
                freq = self._get_frequency(semitones)
                while freq < 220:
                    freq *= 2
                while freq > 880:
                    freq /= 2

                # Soft, human velocity
                velocity = random.uniform(0.55, 0.85)
                # Slight duration variation (humanize)
                duration = self.beat_duration * random.uniform(0.85, 0.95)

                notes.append(Note(freq, duration, self.lead_instrument, velocity))
                total += self.beat_duration

            # Small gap between chords (breathing room)
            if total < target_duration:
                notes.append(Note(0, self.beat_duration * 0.5, InstrumentType.REST, 0))
                total += self.beat_duration * 0.5

            chord_idx += 1
        else:
        # Calm: stepwise motion with long notes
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
                    continue

                freq = self._get_frequency(current_semitones)
                velocity = random.uniform(0.4, 0.7)  # Quieter for calm
                notes.append(Note(freq, duration, self.lead_instrument, velocity))
                total += duration

        return notes

    def generate_bass(self, target_duration: float) -> List[Note]:
        """Bass follows the riff root notes."""
        notes = []
        total = 0.0

        if self.genre["name"] == "Rock":
            riff_pattern = [0, 0, 3, 0, 5, 3, 0, None]
            note_duration = self.beat_duration * 0.5
            beat_count = 0

            while total < target_duration:
                for semitones in riff_pattern:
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
        else:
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