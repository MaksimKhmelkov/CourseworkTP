"""
Melody generation algorithm using music theory principles.
Generates structured melodies with motifs, repetitions, and cadences.
"""

import random
import numpy as np
from typing import List, Tuple, Dict
from generator.presets import InstrumentType


class Note:
    """Represents a single musical note with frequency and duration."""
    
    def __init__(self, frequency: float, duration_sec: float, instrument: InstrumentType):
        self.frequency = frequency
        self.duration_sec = duration_sec
        self.instrument = instrument
    
    def __repr__(self):
        return f"Note(freq={self.frequency:.2f}Hz, dur={self.duration_sec:.2f}s, inst={self.instrument.value})"


class MelodyGenerator:
    """
    Generates algorithmic melodies based on genre presets.
    Uses music theory concepts: scales, motifs, repetitions, cadences.
    """
    
    # Semitone intervals for different scales (relative to tonic)
    SCALES = {
        "major": [0, 2, 4, 5, 7, 9, 11, 12],  # Major scale (Calm genre)
        "minor": [0, 2, 3, 5, 7, 8, 10, 12],  # Natural minor (Rock, Lo-Fi)
    }
    
    # Rhythmic patterns (duration in beats, where 1 beat = 60/BPM seconds)
    RHYTHMS = [0.5, 0.5, 1.0, 1.0, 1.0, 2.0]  # Mix of eighth and quarter notes
    
    def __init__(self, genre: Dict):
        """
        Initialize melody generator with genre settings.
        
        Args:
            genre: Dictionary with genre configuration (from presets.py)
        """
        self.genre = genre
        self.bpm = genre["bpm"]
        self.base_freq = genre["base_freq"]
        self.instruments = genre["instruments"]
        self.complexity = genre["complexity"]
        
        # Determine scale based on genre
        if genre["name"] == "Calm":
            self.scale_type = "major"
        else:
            self.scale_type = "minor"
        
        self.scale_intervals = self.SCALES[self.scale_type]
        self.beat_duration = 60.0 / self.bpm  # Duration of one beat in seconds
    
    def _get_frequency(self, semitones_from_tonic: int) -> float:
        """
        Calculate frequency for a note at given semitones from tonic.
        Formula: f = f0 * 2^(n/12)
        """
        return self.base_freq * (2 ** (semitones_from_tonic / 12))
    
    def _get_random_note_from_scale(self, octave_range: int = 2) -> float:
        """
        Get a random frequency from the current scale within octave range.
        """
        # Choose random interval from scale, possibly in different octaves
        interval = random.choice(self.scale_intervals)
        octave = random.randint(0, octave_range)
        semitones = interval + (octave * 12)
        return self._get_frequency(semitones)
    
    def _get_rhythm_duration(self) -> float:
        """
        Get a random rhythm duration based on genre complexity.
        """
        if self.complexity > 0.6:
            # More complex rhythms for Rock/Lo-Fi
            return random.choice([0.25, 0.5, 0.5, 1.0, 1.0])
        else:
            # Simpler rhythms for Calm
            return random.choice([0.5, 1.0, 1.0, 2.0])
    
    def generate_motif(self, length: int = 6) -> List[Note]:
        """
        Generate a short musical motif (4-8 notes).
        This is the core "idea" of the melody.
        """
        motif = []
        for _ in range(length):
            freq = self._get_random_note_from_scale()
            duration = self._get_rhythm_duration() * self.beat_duration
            instrument = random.choice(self.instruments)
            motif.append(Note(freq, duration, instrument))
        return motif
    
    def transpose_motif(self, motif: List[Note], semitones: int) -> List[Note]:
        """
        Transpose a motif up or down by given semitones.
        """
        transposed = []
        for note in motif:
            # Calculate new frequency
            new_freq = note.frequency * (2 ** (semitones / 12))
            transposed.append(Note(new_freq, note.duration_sec, note.instrument))
        return transposed
    
    def generate_cadence(self) -> List[Note]:
        """
        Generate a cadence (ending phrase) that resolves to the tonic.
        Simple cadence: dominant (5th) -> tonic
        """
        cadence = []
        
        # Dominant note (7 semitones above tonic)
        dominant_freq = self._get_frequency(7)
        cadence.append(Note(dominant_freq, self.beat_duration * 1.5, self.instruments[0]))
        
        # Tonic note (resolution)
        tonic_freq = self.base_freq
        cadence.append(Note(tonic_freq, self.beat_duration * 2.0, self.instruments[0]))
        
        return cadence
    
    def generate_melody(self, target_duration_sec: float = 20.0) -> List[Note]:
        """
        Generate a complete melody with structure:
        - Motif
        - Repetition with variation
        - Cadence (ending)
        
        Args:
            target_duration_sec: Target duration of the melody in seconds.
            
        Returns:
            List of Note objects forming the complete melody.
        """
        melody = []
        current_duration = 0.0
        
        # Generate initial motif
        motif = self.generate_motif(length=6)
        
        # Calculate motif duration
        motif_duration = sum(note.duration_sec for note in motif)
        
        # Add motif and its variations until we reach target duration
        while current_duration < target_duration_sec - 3.0:  # Leave room for cadence
            # Add motif (possibly transposed)
            if random.random() < 0.3:
                # 30% chance to transpose up by 5 semitones (perfect fourth)
                variation = self.transpose_motif(motif, 5)
            elif random.random() < 0.5:
                # 50% chance to transpose down by 7 semitones (perfect fifth)
                variation = self.transpose_motif(motif, -7)
            else:
                # Keep original motif
                variation = motif
            
            melody.extend(variation)
            current_duration += motif_duration
        
        # Add cadence at the end
        cadence = self.generate_cadence()
        melody.extend(cadence)
        
        return melody
    
    def get_melody_info(self, melody: List[Note]) -> Dict:
        """
        Get information about the generated melody.
        """
        total_duration = sum(note.duration_sec for note in melody)
        note_count = len(melody)
        
        return {
            "total_duration_sec": total_duration,
            "note_count": note_count,
            "scale": self.scale_type,
            "bpm": self.bpm,
            "base_frequency": self.base_freq
        }