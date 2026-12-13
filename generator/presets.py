from enum import Enum
from typing import Dict, List
from generator.exceptions import InvalidGenreException


class InstrumentType(Enum):
    """Available instrument types for music generation."""
    SINE = "sine"
    KICK = "kick"
    SNARE = "snare"

GENRES: Dict[str, Dict] = {
    "rock": {
        "name": "Rock",
        "bpm": 130,
        "base_freq": 110.00,  # A2 note
        "instruments": [InstrumentType.SINE, InstrumentType.KICK],
        "complexity": 0.8,
        "description": "Fast tempo, minor key, energetic"
    },
    "calm": {
        "name": "Calm",
        "bpm": 70,
        "base_freq": 261.63,  # C4 note (middle C)
        "instruments": [InstrumentType.SINE],
        "complexity": 0.3,
        "description": "Slow tempo, major key, relaxing"
    },
    "lofi": {
        "name": "Lo-Fi",
        "bpm": 85,
        "base_freq": 146.83,  # D3 note
        "instruments": [InstrumentType.SINE, InstrumentType.KICK],
        "complexity": 0.5,
        "description": "Medium tempo, chill vibes, nostalgic"
    }
}


def get_available_genres() -> List[str]:
    """
    Returns a list of available genre names.
    
    Returns:
        List of genre keys (e.g., ['rock', 'calm', 'lofi'])
    """
    return list(GENRES.keys())


def get_genre(name: str) -> Dict:
    """
    Get genre configuration by name.
    
    Args:
        name: Genre name (case-insensitive)
        
    Returns:
        Dictionary with genre settings
        
    Raises:
        InvalidGenreException: If genre is not found
    """
    genre_key = name.lower().strip()
    
    if genre_key not in GENRES:
        available = get_available_genres()
        raise InvalidGenreException(genre_key, available)
    
    return GENRES[genre_key]


def display_genres() -> str:
    """
    Format available genres for display in CLI.
    
    Returns:
        Formatted string with genre information
    """
    output = "Available genres:\n"
    output += "-" * 50 + "\n"
    
    for key, genre in GENRES.items():
        # Получаем названия инструментов
        instruments = ", ".join([inst.value for inst in genre["instruments"]])
        # Используем genre["name"] для отображения (Rock, Calm, Lo-Fi)
        output += f"  {genre['name']:10} | BPM: {genre['bpm']:3} | Instruments: {instruments}\n"
        output += f"  {'':10} | {genre['description']}\n"
        output += "-" * 50 + "\n"
    
    return output