"""
Test script for genre presets (Issue #3, Lab 1 connection).
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generator.presets import (
    InstrumentType,
    GENRES,
    get_available_genres,
    get_genre,
    display_genres
)
from generator.exceptions import InvalidGenreException


def test_presets():
    """Test all genre preset functionality."""
    print("Testing genre presets...\n")
    
    # Test 1: Check GENRES dictionary structure (Lab 1: containers)
    print("1. Testing GENRES dictionary structure:")
    assert isinstance(GENRES, dict), "GENRES should be a dictionary"
    assert len(GENRES) == 3, f"Expected 3 genres, got {len(GENRES)}"
    print(f"GENRES contains {len(GENRES)} genres: {list(GENRES.keys())}")
    
    # Test 2: Check InstrumentType enum
    print("\n2. Testing InstrumentType enum:")
    assert InstrumentType.SINE.value == "sine"
    assert InstrumentType.KICK.value == "kick"
    print(f"InstrumentType has {len(InstrumentType)} types")
    
    # Test 3: Get available genres list (Lab 1: list container)
    print("\n3. Testing get_available_genres():")
    available = get_available_genres()
    assert isinstance(available, list), "Should return a list"
    assert "rock" in available
    assert "calm" in available
    assert "lofi" in available
    print(f"Available genres: {available}")
    
    # Test 4: Get specific genre
    print("\n4. Testing get_genre():")
    rock = get_genre("rock")
    assert rock["name"] == "Rock"
    assert rock["bpm"] == 130
    assert rock["base_freq"] == 110.00
    assert InstrumentType.SINE in rock["instruments"]
    assert InstrumentType.KICK in rock["instruments"]
    print(f"Rock genre: BPM={rock['bpm']}, instruments={[i.value for i in rock['instruments']]}")
    
    # Test 5: Case-insensitive lookup
    print("\n5. Testing case-insensitive lookup:")
    calm1 = get_genre("Calm")
    calm2 = get_genre("CALM")
    calm3 = get_genre("  calm  ")
    assert calm1 == calm2 == calm3
    print(f"'Calm', 'CALM', '  calm  ' all return same result")
    
    # Test 6: Invalid genre raises exception
    print("\n6. Testing invalid genre exception:")
    try:
        get_genre("jazz")
        print("Should have raised InvalidGenreException")
    except InvalidGenreException as e:
        print(f"InvalidGenreException raised: {e}")
    
    # Test 7: Display genres
    print("\n7. Testing display_genres():")
    display = display_genres()
    assert "Rock" in display
    assert "Calm" in display
    assert "Lo-Fi" in display
    print("Display output contains all genres")
    print("\n" + display)
    
    print("\nAll preset tests passed!")


if __name__ == "__main__":
    test_presets()