"""
Music Generator - Core package.
"""

__version__ = "1.1.0"
__author__ = "Maksim Khmelkov"

from generator.exceptions import (
    MusicException, InvalidGenreException, AudioGenerationException,
    FileWriteException, Mp3EncodingException
)
from generator.presets import (
    InstrumentType, GENRES, get_available_genres, get_genre, display_genres
)
from generator.instruments import (
    Instrument, SineInstrument, TriangleInstrument, PadInstrument,
    BassInstrument, SawInstrument, GuitarInstrument,  # ← добавь
    KickInstrument, SnareInstrument, HiHatInstrument,
    RestInstrument, SAMPLE_RATE
)
from generator.melody import Note, MelodyGenerator
from generator.renderer import AudioRenderer
from generator.encoder import Mp3Encoder