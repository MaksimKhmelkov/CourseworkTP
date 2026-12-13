"""
Test script for MP3 encoding (Issue #7).
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generator.encoder import Mp3Encoder
from generator.exceptions import Mp3EncodingException


def test_encoder():
    """Test MP3 encoding functionality."""
    print("Testing MP3 encoder...\n")
    
    # Initialize encoder (192 kbps, mono, 44100 Hz)
    encoder = Mp3Encoder(sample_rate=44100, channels=1, bitrate=192)
    
    # Test 1: Encode existing WAV file
    wav_file = "test_calm.wav"
    mp3_file = "test_calm.mp3"
    
    if not os.path.exists(wav_file):
        print(f"{wav_file} not found. Please run test_renderer.py first.")
        return
        
    print(f"1. Encoding {wav_file} to {mp3_file}:")
    encoder.encode_wav_to_mp3(wav_file, mp3_file)
    
    assert os.path.exists(mp3_file), "MP3 file should be created"
    size = os.path.getsize(mp3_file)
    print(f"MP3 file created successfully.")
    print(f"File size: {size / 1024:.1f} KB")
    print(f"Listen to: {mp3_file}")
    print()
    
    # Test 2: Invalid file path should raise exception
    print("2. Testing invalid file path:")
    try:
        encoder.encode_wav_to_mp3("nonexistent.wav", "out.mp3")
        print("Should have raised exception")
    except Mp3EncodingException as e:
        print(f"Caught exception: {e}")
    print()
    
    print("All encoder tests passed!")


if __name__ == "__main__":
    test_encoder()