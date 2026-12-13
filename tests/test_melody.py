"""
Test script for melody generation algorithm (Issue #5).
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generator.presets import get_genre
from generator.melody import MelodyGenerator, Note


def test_melody():
    """Test melody generation functionality."""
    print("Testing melody generation...\n")
    
    # Test 1: Generate melody for each genre
    genres = ["rock", "calm", "lofi"]
    
    for genre_name in genres:
        print(f"1. Testing {genre_name.upper()} genre:")
        genre = get_genre(genre_name)
        generator = MelodyGenerator(genre)
        
        melody = generator.generate_melody(target_duration_sec=20.0)
        
        assert isinstance(melody, list), "Must return a list of notes"
        assert len(melody) > 0, "Melody should not be empty"
        assert all(isinstance(note, Note) for note in melody), "All items must be Note objects"
        
        # Check that all notes have valid frequencies
        for note in melody:
            assert note.frequency > 0, "Frequency must be positive"
            assert note.duration_sec > 0, "Duration must be positive"
        
        # Get melody info
        info = generator.get_melody_info(melody)
        
        print(f"Generated {info['note_count']} notes")
        print(f"Total duration: {info['total_duration_sec']:.2f} seconds")
        print(f"Scale: {info['scale']}, BPM: {info['bpm']}")
        print(f"First note: {melody[0]}")
        print(f"Last note: {melody[-1]}")
        print()
    
    # Test 2: Motif generation
    print("2. Testing motif generation:")
    genre = get_genre("calm")
    generator = MelodyGenerator(genre)
    
    motif = generator.generate_motif(length=4)
    assert len(motif) == 4, "Motif should have exactly 4 notes"
    print(f"Generated motif with {len(motif)} notes")
    for i, note in enumerate(motif):
        print(f"Note {i+1}: {note}")
    print()
    
    # Test 3: Transposition
    print("3. Testing transposition:")
    transposed = generator.transpose_motif(motif, 5)  # Up by 5 semitones
    assert len(transposed) == len(motif), "Transposed motif should have same length"
    
    # Check that frequencies are higher
    for original, transposed_note in zip(motif, transposed):
        assert transposed_note.frequency > original.frequency, "Transposed note should be higher"
    
    print(f"Transposed motif up by 5 semitones")
    print(f"Original first note: {motif[0].frequency:.2f} Hz")
    print(f"Transposed first note: {transposed[0].frequency:.2f} Hz")
    print()
    
    # Test 4: Cadence generation
    print("4. Testing cadence generation:")
    cadence = generator.generate_cadence()
    assert len(cadence) == 2, "Cadence should have 2 notes (dominant -> tonic)"
    print(f"   ✓ Generated cadence with {len(cadence)} notes")
    for i, note in enumerate(cadence):
        print(f"     Cadence note {i+1}: {note}")
    print()
    
    print("All melody generation tests passed!")


if __name__ == "__main__":
    test_melody()