"""
Basic music generation settings.
"""

from enum import Enum
from typing import Dict, List


class InstrumentType(Enum):
    """Available instruments."""
    LEAD = "lead"          # Main melody (piano-like)
    GUITAR = "guitar"      # Acoustic guitar (occasional)
    STRINGS = "strings"    # Background pad (always playing)
    BELL = "bell"          # Accent chimes
    BASS = "bass"          # Bass instrument
    KICK = "kick"          # Bass drum
    SNARE = "snare"        # Snare drum
    HIHAT = "hihat"        # Hi-hat cymbal
    REST = "rest"          # Silence/pause


# Default generation settings
DEFAULT_SETTINGS: Dict = {
    "bpm": 100,                    # Tempo (beats per minute)
    "base_freq": 220.0,            # Base frequency (Hz) - A3
    "scale_type": "minor",         # Scale type: "major" or "minor"
    "duration_sec": 20.0,          # Total duration in seconds
    "alpha": 1.5,                  # Graph weight parameter (higher = smoother)
    "min_note": 48,                # Minimum MIDI note (C3)
    "max_note": 84,                # Maximum MIDI note (C6)
}


# Scale intervals in semitones
SCALES: Dict[str, List[int]] = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
}


def get_scale_intervals(scale_type: str) -> List[int]:
    """Get scale intervals for given scale type."""
    return SCALES.get(scale_type, SCALES["minor"])


def midi_to_freq(midi_note: int) -> float:
    """Convert MIDI note number to frequency in Hz."""
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))