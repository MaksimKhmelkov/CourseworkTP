"""
Melody generation with genre-specific strategies.
Generates multi-track music: lead melody, bass line, and drum pattern.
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
            # Find current position in scale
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
        # Occasionally add a rest for breathing
        if random.random() < 0.15:
            return 0.0
        return base * self.beat_duration

    def generate_lead(self, target_duration: float) -> List[Note]:
        """Generate lead melody."""
        notes = []
        current_semitones = 0
        total = 0.0

        while total < target_duration:
            current_semitones = self._next_scale_semitone(current_semitones)
            # Keep within reasonable range (avoid whistle)
            if current_semitones > 24:
                current_semitones -= 12
            if current_semitones < -12:
                current_semitones += 12

            duration = self._random_duration()
            if duration == 0.0:
                # Rest
                notes.append(Note(0, self.beat_duration * 0.5, InstrumentType.REST, 0))
                total += self.beat_duration * 0.5
                continue

            freq = self._get_frequency(current_semitones)
            velocity = random.uniform(0.5, 0.9)
            notes.append(Note(freq, duration, self.lead_instrument, velocity))
            total += duration

        return notes

    def generate_bass(self, target_duration: float) -> List[Note]:
        """Generate bass line: root notes on each beat."""
        notes = []
        total = 0.0
        # Simple progression: tonic -> subdominant -> dominant -> tonic
        progression = [0, 5, 7, 0]
        step_idx = 0

        while total < target_duration:
            semitones = progression[step_idx % len(progression)] - 12  # One octave down
            freq = self._get_frequency(semitones)
            duration = self.beat_duration * 2  # Half notes
            notes.append(Note(freq, duration, self.bass_instrument, 0.7))
            total += duration
            step_idx += 1

        return notes

    def generate_drums(self, target_duration: float) -> List[Tuple[float, InstrumentType]]:
        """
        Generate drum pattern as list of (start_time, instrument) events.
        """
        events = []
        total = 0.0
        beat = self.beat_duration

        while total < target_duration:
            # Kick on beat 1 and 3
            if InstrumentType.KICK in self.drums:
                events.append((total, InstrumentType.KICK))
                if beat * 2 < target_duration - total:
                    events.append((total + beat * 2, InstrumentType.KICK))

            # Snare on beat 2 and 4
            if InstrumentType.SNARE in self.drums:
                events.append((total + beat, InstrumentType.SNARE))
                events.append((total + beat * 3, InstrumentType.SNARE))

            # Hi-hat on every half beat
            if InstrumentType.Hihat in self.drums:
                for i in range(4):
                    events.append((total + beat * i * 0.5, InstrumentType.Hihat))

            total += beat * 4  # One bar (4/4)

        return events

    def generate_melody(self, target_duration_sec: float = 20.0) -> Dict[str, list]:
        """
        Returns a dict with three tracks:
          { 'lead': [Note...], 'bass': [Note...], 'drums': [(time, inst)...] }
        """
        lead = self.generate_lead(target_duration_sec)
        bass = self.generate_bass(target_duration_sec)
        drums = self.generate_drums(target_duration_sec)
        return {"lead": lead, "bass": bass, "drums": drums}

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