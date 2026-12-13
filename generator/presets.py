"""
Genre presets and configuration for music generation.
Lab 1 connection: Python containers (dict, list, Enum).
"""

from enum import Enum
from typing import Dict, List
from generator.exceptions import InvalidGenreException


class InstrumentType(Enum):
    SINE = "sine"
    TRIANGLE = "triangle"
    PAD = "pad"
    BASS = "bass"
    SAW = "saw"
    GUITAR = "guitar" 
    KICK = "kick"
    SNARE = "snare"
    Hihat = "hihat"
    REST = "rest"


GENRES: Dict[str, Dict] = {
    "rock": {
        "name": "Rock",
        "bpm": 120,
        "base_freq": 110.00,          # A2
        "scale": "minor",
        "lead": InstrumentType.GUITAR,
        "bass": InstrumentType.BASS,  # Deep bass
        "drums": [InstrumentType.KICK, InstrumentType.SNARE, InstrumentType.Hihat],
        "note_duration_range": (0.4, 0.9),
        "step_probability": 0.55,
        "octave_range": 1,
        "complexity": 0.8,
        "description": "Fast tempo, minor key, sawtooth lead, full drum kit"
    },
    "calm": {
        "name": "Calm",
        "bpm": 60,
        "base_freq": 261.63,          # C4
        "scale": "major",
        "lead": InstrumentType.TRIANGLE,  # Soft flute-like
        "bass": InstrumentType.PAD,       # Warm pad underneath
        "drums": [],                       # No drums
        "note_duration_range": (1.0, 2.0),
        "step_probability": 0.9,
        "octave_range": 1,
        "complexity": 0.3,
        "description": "Slow tempo, major key, soft triangle lead, warm pad, no drums"
    },
    "lofi": {
        "name": "Lo-Fi",
        "bpm": 80,
        "base_freq": 146.83,          # D3
        "scale": "minor",
        "lead": InstrumentType.TRIANGLE,
        "bass": InstrumentType.BASS,
        "drums": [InstrumentType.KICK, InstrumentType.Hihat],
        "note_duration_range": (0.6, 1.2),
        "step_probability": 0.75,
        "octave_range": 1,
        "complexity": 0.5,
        "description": "Medium tempo, chill triangle lead, soft bass, kick+hihat"
    }
}


def get_available_genres() -> List[str]:
    return list(GENRES.keys())


def get_genre(name: str) -> Dict:
    genre_key = name.lower().strip()
    if genre_key not in GENRES:
        raise InvalidGenreException(genre_key, get_available_genres())
    return GENRES[genre_key]


def display_genres() -> str:
    output = "Available genres:\n"
    output += "-" * 60 + "\n"
    for key, genre in GENRES.items():
        drums = ", ".join([d.value for d in genre["drums"]]) if genre["drums"] else "none"
        output += f"  {genre['name']:10} | BPM: {genre['bpm']:3} | Lead: {genre['lead'].value:8} | Drums: {drums}\n"
        output += f"  {'':10} | {genre['description']}\n"
        output += "-" * 60 + "\n"
    return output