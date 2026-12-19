"""
Music Generator - Core package.
"""

__version__ = "2.0.0"
__author__ = "Maksim Khmelkov"

from generator.exceptions import (
    MusicException,
    AudioGenerationException,
    FileWriteException,
    Mp3EncodingException
)
from generator.presets import (
    InstrumentType,
    DEFAULT_SETTINGS,
    SCALES,
    get_scale_intervals,
    midi_to_freq
)
from generator.instruments import (
    Instrument,
    LeadInstrument,
    BassInstrument,
    KickInstrument,
    SnareInstrument,
    HiHatInstrument,
    RestInstrument,
    INSTRUMENTS,
    SAMPLE_RATE
)
from generator.melody import Note, MelodyGraph, MelodyGenerator
from generator.renderer import AudioRenderer
from generator.encoder import Mp3Encoder

__all__ = [
    "MusicException",
    "AudioGenerationException",
    "FileWriteException",
    "Mp3EncodingException",
    "InstrumentType",
    "DEFAULT_SETTINGS",
    "SCALES",
    "get_scale_intervals",
    "midi_to_freq",
    "Instrument",
    "LeadInstrument",
    "BassInstrument",
    "KickInstrument",
    "SnareInstrument",
    "HiHatInstrument",
    "RestInstrument",
    "INSTRUMENTS",
    "SAMPLE_RATE",
    "Note",
    "MelodyGraph",
    "MelodyGenerator",
    "AudioRenderer",
    "Mp3Encoder",
]