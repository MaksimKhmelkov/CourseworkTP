"""
Test script for audio renderer and WAV export (Issue #6).
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generator.presets import get_genre
from generator.melody import MelodyGenerator
from generator.renderer import AudioRenderer


def test_renderer():
    """Test audio rendering and WAV export functionality."""
    print("Testing audio renderer...\n")
    
    # Initialize renderer
    renderer = AudioRenderer()
    
    # Test 1: Render and save for each genre
    genres = ["rock", "calm", "lofi"]
    
    for genre_name in genres:
        print(f"1. Testing {genre_name.upper()} genre:")
        
        # Generate melody
        genre = get_genre(genre_name)
        melody_gen = MelodyGenerator(genre)
        melody = melody_gen.generate_melody(target_duration_sec=20.0)
        
        # Render and save
        output_file = f"test_{genre_name}.wav"
        stats = renderer.render_and_save(melody, output_file)
        
        # Verify file was created
        assert os.path.exists(output_file), f"File {output_file} should exist"
        file_size = os.path.getsize(output_file)
        assert file_size > 0, "File should not be empty"
        
        print(f"Rendered {stats['sample_count']} samples")
        print(f"Duration: {stats['duration_sec']:.2f} seconds")
        print(f"Saved to: {output_file} ({file_size / 1024:.1f} KB)")
        print(f"Listen to: {output_file}")
        print()
    
    # Test 2: Render single note
    print("2. Testing single note rendering:")
    from generator.melody import Note
    from generator.presets import InstrumentType
    
    note = Note(440.0, 1.0, InstrumentType.SINE)  # A4, 1 second
    samples = renderer.render_note(note)
    
    assert len(samples) > 0, "Should generate samples"
    assert len(samples) == 44100, "Should be 1 second at 44100 Hz"
    print(f"Rendered {len(samples)} samples for A4 note")
    print()
    
    # Test 3: Empty melody should raise exception
    print("3. Testing empty melody exception:")
    try:
        renderer.render_melody([])
        print("Should have raised exception")
    except Exception as e:
        print(f"Caught exception: {type(e).__name__}")
    print()
    
    print("All renderer tests passed!")


if __name__ == "__main__":
    test_renderer()