"""
Test script for console interface and input validation (Issue #8, Lab 2 connection).
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generator.presets import get_available_genres
from main import InputValidator


def test_validator():
    """Test input validation with regex (Lab 2)."""
    print("Testing input validation (Lab 2 - Regular Expressions)...\n")
    
    validator = InputValidator()
    available_genres = get_available_genres()
    
    # Test 1: Valid genre inputs
    print("1. Testing valid genre inputs:")
    valid_inputs = ['rock', 'ROCK', 'Calm', '  lofi  ', 'Rock']
    for inp in valid_inputs:
        result = validator.validate_genre(inp, available_genres)
        assert result is not None, f"Should accept: {inp}"
        print(f"'{inp}' -> '{result}'")
    print()
    
    # Test 2: Invalid genre inputs
    print("2. Testing invalid genre inputs:")
    invalid_inputs = ['jazz', '123', 'rock!', 'calm music', '', '   ']
    for inp in invalid_inputs:
        result = validator.validate_genre(inp, available_genres)
        assert result is None, f"Should reject: {inp}"
        print(f"Rejected: '{inp}'")
    print()
    
    # Test 3: Valid filenames
    print("3. Testing valid filenames:")
    valid_files = ['song.mp3', 'my_song.wav', 'track-1.mp3', 'music_2024.wav']
    for fname in valid_files:
        assert validator.validate_filename(fname), f"Should accept: {fname}"
        print(f"'{fname}'")
    print()
    
    # Test 4: Invalid filenames
    print("4. Testing invalid filenames:")
    invalid_files = ['song.txt', 'my song.mp3', 'file!.wav', 'test.mp4', '']
    for fname in invalid_files:
        assert not validator.validate_filename(fname), f"Should reject: {fname}"
        print(f"Rejected: '{fname}'")
    print()
    
    # Test 5: Yes/No validation
    print("5. Testing yes/no validation:")
    yes_inputs = ['yes', 'YES', 'y', 'Y']
    no_inputs = ['no', 'NO', 'n', 'N']
    
    for inp in yes_inputs:
        result = validator.validate_yes_no(inp)
        assert result is True, f"Should return True for: {inp}"
        print(f"'{inp}' -> True")
    
    for inp in no_inputs:
        result = validator.validate_yes_no(inp)
        assert result is False, f"Should return False for: {inp}"
        print(f"'{inp}' -> False")
    
    invalid_yn = ['maybe', '123', '']
    for inp in invalid_yn:
        result = validator.validate_yes_no(inp)
        assert result is None, f"Should return None for: {inp}"
        print(f"Rejected: '{inp}'")
    print()
    
    print("All validation tests passed!")
    print("\nLab 2 Connection: Regular expressions used for input validation")


if __name__ == "__main__":
    test_validator()