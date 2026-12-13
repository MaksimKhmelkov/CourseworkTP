"""
Music Generator - Core package for algorithmic music generation.
"""

__version__ = "1.0.0"
__author__ = "Maksim Khmelkov"

from generator.exceptions import (
    MusicException,
    InvalidGenreException,
    AudioGenerationException,
    FileWriteException,
    Mp3EncodingException
)

from generator.presets import (
    InstrumentType,
    GENRES,
    get_available_genres,
    get_genre,
    display_genres
)

from generator.instruments import (
    Instrument,
    SineInstrument,
    KickInstrument,
    SAMPLE_RATE
)

from generator.melody import (
    Note,
    MelodyGenerator
)

from generator.renderer import AudioRenderer
from generator.encoder import Mp3Encoder

__all__ = [
    "MusicException",
    "InvalidGenreException",
    "AudioGenerationException",
    "FileWriteException",
    "Mp3EncodingException",
    "InstrumentType",
    "GENRES",
    "get_available_genres",
    "get_genre",
    "display_genres",
    "Instrument",
    "SineInstrument",
    "KickInstrument",
    "SAMPLE_RATE",
    "Note",
    "MelodyGenerator",
    "AudioRenderer",
    "Mp3Encoder"
]