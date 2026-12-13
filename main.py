"""
Main entry point for Music Generator application.
Implements interactive console interface with regex-based input validation (Lab 2 connection).
"""

import re
import sys
import os
from typing import Optional

from generator.presets import get_genre, get_available_genres, display_genres
from generator.melody import MelodyGenerator
from generator.renderer import AudioRenderer
from generator.encoder import Mp3Encoder
from generator.exceptions import (
    MusicException,
    InvalidGenreException,
    AudioGenerationException,
    FileWriteException,
    Mp3EncodingException
)


class InputValidator:
    """
    Validates user input using regular expressions (Lab 2 connection).
    """
    
    @staticmethod
    def validate_genre(genre_input: str, available_genres: list) -> Optional[str]:
        """
        Validate genre input using regex pattern matching.
        
        Args:
            genre_input: User input string.
            available_genres: List of valid genre names.
            
        Returns:
            Validated genre name (lowercase) or None if invalid.
        """
        # Regex pattern: only letters, no spaces or special characters
        pattern = r'^[a-zA-Z]+$'
        
        if not re.match(pattern, genre_input.strip()):
            return None
        
        genre_lower = genre_input.strip().lower()
        
        if genre_lower not in available_genres:
            return None
        
        return genre_lower
    
    @staticmethod
    def validate_filename(filename: str) -> bool:
        """
        Validate output filename using regex.
        
        Args:
            filename: Proposed filename.
            
        Returns:
            True if valid, False otherwise.
        """
        # Regex pattern: alphanumeric, hyphens, underscores, dots; no spaces or special chars
        pattern = r'^[a-zA-Z0-9_-]+\.(wav|mp3)$'
        return bool(re.match(pattern, filename.strip()))
    
    @staticmethod
    def validate_yes_no(answer: str) -> Optional[bool]:
        """
        Validate yes/no input.
        
        Returns:
            True for yes, False for no, None if invalid.
        """
        pattern = r'^(yes|no|y|n)$'
        
        if not re.match(pattern, answer.strip().lower()):
            return None
        
        return answer.strip().lower() in ['yes', 'y']


def display_welcome():
    """Display welcome message and project info."""
    print("=" * 60)
    print("🎵 MUSIC GENERATOR")
    print("=" * 60)
    print("Algorithmic music generation service")
    print("Coursework for 'Programming Technologies' discipline")
    print("=" * 60)
    print()


def display_menu():
    """Display main menu options."""
    print("Menu:")
    print("  1. Generate music")
    print("  2. View available genres")
    print("  3. Exit")
    print()


def generate_music():
    """Main music generation workflow."""
    print("\n--- Music Generation ---\n")
    
    # Get available genres
    available_genres = get_available_genres()
    
    # Display genres
    print(display_genres())
    
    # Get genre input with validation
    validator = InputValidator()
    
    while True:
        genre_input = input("Enter genre name (rock/calm/lofi): ").strip()
        
        validated_genre = validator.validate_genre(genre_input, available_genres)
        
        if validated_genre:
            break
        else:
            print(f"❌ Invalid input. Please enter one of: {', '.join(available_genres)}")
            print("   (Only letters allowed, no spaces or special characters)\n")
    
    # Get genre configuration
    try:
        genre = get_genre(validated_genre)
    except InvalidGenreException as e:
        print(f"❌ Error: {e}")
        return
    
    print(f"\n✓ Selected genre: {genre['name']}")
    print(f"  BPM: {genre['bpm']}")
    print(f"  Instruments: {', '.join([inst.value for inst in genre['instruments']])}")
    print()
    
    # Get output filename with validation
    while True:
        filename_input = input("Enter output filename (e.g., my_song.mp3): ").strip()
        
        if validator.validate_filename(filename_input):
            break
        else:
            print("❌ Invalid filename. Use format: name.wav or name.mp3")
            print("   (Only letters, numbers, hyphens, underscores allowed)\n")
    
    # Generate melody
    print("\n🎼 Generating melody...")
    melody_generator = MelodyGenerator(genre)
    melody = melody_generator.generate_melody(target_duration_sec=20.0)
    
    melody_info = melody_generator.get_melody_info(melody)
    print(f"✓ Generated {melody_info['note_count']} notes")
    print(f"✓ Duration: {melody_info['total_duration_sec']:.2f} seconds")
    print()
    
    # Render to WAV
    print("🔊 Rendering audio...")
    renderer = AudioRenderer()
    
    wav_filename = filename_input.replace('.mp3', '.wav')
    wav_stats = renderer.render_and_save(melody, wav_filename)
    
    print(f"✓ Saved WAV: {wav_stats['output_file']}")
    print(f"  Duration: {wav_stats['duration_sec']:.2f} seconds")
    print(f"  Samples: {wav_stats['sample_count']}")
    print()
    
    # Encode to MP3 (if requested)
    if filename_input.endswith('.mp3'):
        print("💿 Encoding to MP3...")
        encoder = Mp3Encoder(sample_rate=44100, channels=1, bitrate=192)
        
        try:
            encoder.encode_wav_to_mp3(wav_filename, filename_input)
            mp3_size = os.path.getsize(filename_input)
            print(f"✓ Saved MP3: {filename_input}")
            print(f"  Size: {mp3_size / 1024:.1f} KB")
            
            # Clean up WAV file
            os.remove(wav_filename)
            print(f"✓ Removed temporary WAV file")
            
        except Mp3EncodingException as e:
            print(f"❌ MP3 encoding error: {e}")
            print(f"   WAV file is still available: {wav_filename}")
            return
    
    print(f"\n✅ Music generation complete!")
    print(f"📁 File saved: {os.path.abspath(filename_input)}")
    print()


def main():
    """Main application loop."""
    display_welcome()
    
    while True:
        display_menu()
        
        choice = input("Select option (1-3): ").strip()
        
        if choice == '1':
            try:
                generate_music()
            except MusicException as e:
                print(f"\n❌ Music generation error: {e}")
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                print("   Please try again or contact support.")
        
        elif choice == '2':
            print("\n" + display_genres())
        
        elif choice == '3':
            print("\n👋 Goodbye! Thank you for using Music Generator.")
            sys.exit(0)
        
        else:
            print("\n❌ Invalid option. Please enter 1, 2, or 3.\n")


if __name__ == "__main__":
    main()