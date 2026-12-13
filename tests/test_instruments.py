"""
Test script for audio instrument synthesis (Issue #4).
"""

import numpy as np
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from scipy.io import wavfile
from generator.instruments import SineInstrument, KickInstrument, SAMPLE_RATE
from generator.exceptions import AudioGenerationException


def test_instruments():
    """Test all instrument synthesis functionality."""
    print("Testing audio instruments...\n")
    
    # Test 1: Sine wave generation
    print("1. Testing SineInstrument:")
    sine = SineInstrument()
    sine_samples = sine.generate(1.0, 440.0) # 1 second, 440 Hz (A4 note)
    
    assert isinstance(sine_samples, np.ndarray), "Must return numpy array"
    assert sine_samples.dtype == np.float32, "Must be float32"
    assert len(sine_samples) == SAMPLE_RATE, f"Expected {SAMPLE_RATE} samples for 1 sec"
    assert np.max(np.abs(sine_samples)) <= 1.0, "Samples must be between -1.0 and 1.0"
    print(f"Generated {len(sine_samples)} samples. Max amplitude: {np.max(np.abs(sine_samples)):.2f}")
    
    # Save a tiny WAV file so you can HEAR it!
    wavfile.write("test_sine.wav", SAMPLE_RATE, (sine_samples * 32767).astype(np.int16))
    print("Saved 'test_sine.wav' (listen to it!)")

    # Test 2: Kick drum generation
    print("\n2. Testing KickInstrument:")
    kick = KickInstrument()
    kick_samples = kick.generate(0.3, 60.0) # 0.3 seconds
    
    assert len(kick_samples) == int(0.3 * SAMPLE_RATE)
    assert np.max(np.abs(kick_samples)) <= 1.0
    print(f"Generated {len(kick_samples)} samples for kick drum.")
    
    wavfile.write("test_kick.wav", SAMPLE_RATE, (kick_samples * 32767).astype(np.int16))
    print("Saved 'test_kick.wav' (listen to it!)")

    # Test 3: Invalid parameters
    print("\n3. Testing invalid parameters:")
    try:
        sine.generate(-1.0, 440.0)
        print("Should have raised exception for negative duration")
    except AudioGenerationException as e:
        print(f"Caught exception: {e}")
        
    try:
        sine.generate(1.0, -100.0)
        print("Should have raised exception for negative frequency")
    except AudioGenerationException as e:
        print(f"Caught exception: {e}")

    print("\nAll instrument tests passed!")


if __name__ == "__main__":
    test_instruments()