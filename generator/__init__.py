"""
Music Generator - Core package for algorithmic music generation.
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from generator.exceptions import (
    MusicException,
    InvalidGenreException,
    AudioGenerationException,
    FileWriteException,
    Mp3EncodingException
)

__all__ = [
    "MusicException",
    "InvalidGenreException",
    "AudioGenerationException",
    "FileWriteException",
    "Mp3EncodingException"
]