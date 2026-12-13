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
    AMBIENT_PAD = "ambient_pad"
    RHODES = "rhodes"
    BASS = "bass"
    SAW = "saw"
    GUITAR = "guitar"
    KICK = "kick"
    SNARE = "snare"
    Hihat = "hihat"
    REST = "rest"
    VINYL = "vinyl"


GENRES: Dict[str, Dict] = {
    "rock": {
        "name": "Rock",
        "bpm": 120,
        "base_freq": 110.00,
        "scale": "minor",
        "lead": InstrumentType.GUITAR,
        "bass": InstrumentType.BASS,
        "drums": [InstrumentType.KICK, InstrumentType.SNARE, InstrumentType.Hihat],
        "note_duration_range": (0.15, 0.35),
        "step_probability": 0.4,
        "octave_range": 1,
        "complexity": 0.8,
        "description": "Fast tempo, minor key, electric guitar lead, full drum kit"
    },
    "calm": {
        "name": "Calm",
        "bpm": 50,
        "base_freq": 261.63,
        "scale": "major",
        "lead": InstrumentType.AMBIENT_PAD,
        "bass": InstrumentType.AMBIENT_PAD,
        "drums": [],
        "note_duration_range": (3.0, 6.0),
        "step_probability": 0.95,
        "octave_range": 1,
        "complexity": 0.2,
        "description": "Very slow tempo, major key, ambient pad, no drums, meditative"
    },
    "lofi": {
        "name": "Lo-Fi",
        "bpm": 75,
        "base_freq": 146.83,
        "scale": "minor",
        "lead": InstrumentType.RHODES,
        "bass": InstrumentType.BASS,
        "drums": [InstrumentType.KICK, InstrumentType.Hihat],
        "vinyl_crackle": True,
        "note_duration_range": (0.5, 1.0),
        "step_probability": 0.75,
        "octave_range": 1,
        "complexity": 0.5,
        "description": "Medium tempo, Rhodes electric piano, vinyl crackle, chill beats"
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