"""
Test script for custom exceptions (Issue #2).
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generator.exceptions import (
    MusicException,
    InvalidGenreException,
    AudioGenerationException,
    FileWriteException,
    Mp3EncodingException
)


def test_exceptions():
    """Test all custom exceptions."""
    print("Testing custom exceptions...\n")
    
    # Test 1: Base exception
    try:
        raise MusicException("Test base exception")
    except MusicException as e:
        print(f"MusicException: {e}")
    
    # Test 2: Invalid genre
    try:
        raise InvalidGenreException("jazz", ["rock", "calm", "lofi"])
    except InvalidGenreException as e:
        print(f"InvalidGenreException: {e}")
    
    # Test 3: Audio generation error
    try:
        raise AudioGenerationException("Invalid frequency", "frequency", -100)
    except AudioGenerationException as e:
        print(f"✓ AudioGenerationException: {e}")
    
    # Test 4: File write error
    try:
        raise FileWriteException("output.mp3", "Permission denied")
    except FileWriteException as e:
        print(f"FileWriteException: {e}")
    
    # Test 5: MP3 encoding error
    try:
        raise Mp3EncodingException("Invalid PCM data", "encoding")
    except Mp3EncodingException as e:
        print(f"Mp3EncodingException: {e}")
    
    # Test 6: Catch all music exceptions
    print("\nTesting base class catch:")
    exceptions = [
        InvalidGenreException("test"),
        AudioGenerationException("test"),
        FileWriteException("test.mp3"),
        Mp3EncodingException("test")
    ]
    
    for exc in exceptions:
        try:
            raise exc
        except MusicException as e:
            print(f"  ✓ Caught: {type(e).__name__}")
    
    print("\nAll exception tests passed!")


if __name__ == "__main__":
    test_exceptions()