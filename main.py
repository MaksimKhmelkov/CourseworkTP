"""
Main entry point for Music Generator application.
Implements interactive console interface with regex-based input validation (Lab 2 connection).
"""
import random
import time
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

# Initialize random with high-precision seed for unique melodies every run
random.seed(time.time_ns() ^ (os.getpid() * 1000003))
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
    print(" MUSIC GENERATOR")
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
    available_genres = get_available_genres()
    print(display_genres())

    validator = InputValidator()
    while True:
        genre_input = input("Enter genre name (rock/calm/lofi): ").strip()
        validated_genre = validator.validate_genre(genre_input, available_genres)
        if validated_genre:
            break
        print(f"Invalid input. Available: {', '.join(available_genres)}")

    genre = get_genre(validated_genre)
    print(f"\nSelected: {genre['name']} | BPM: {genre['bpm']} | "
          f"Lead: {genre['lead'].value} | Bass: {genre['bass'].value}")

    while True:
        filename_input = input("Enter output filename (e.g., my_song.mp3): ").strip()
        if validator.validate_filename(filename_input):
            break
        print("Invalid filename. Use: name.wav or name.mp3")

    print("\nGenerating melody (lead + bass + drums)...")
    melody_generator = MelodyGenerator(genre)
    tracks = melody_generator.generate_melody(target_duration_sec=20.0)
    info = melody_generator.get_melody_info(tracks)
    print(f"Lead notes: {info['lead_notes']}")
    print(f"Bass notes: {info['bass_notes']}")
    print(f"Drum events: {info['drum_events']}")
    print(f"Duration: {info['total_duration_sec']:.2f} sec")

    print("\nRendering audio with reverb...")
    renderer = AudioRenderer()
    wav_filename = filename_input.replace('.mp3', '.wav')
    stats = renderer.render_and_save(tracks, wav_filename)
    print(f"WAV saved: {stats['output_file']} ({stats['duration_sec']:.2f}s)")

    if filename_input.endswith('.mp3'):
        print("Encoding to MP3...")
        encoder = Mp3Encoder(sample_rate=44100, channels=1, bitrate=192)
        encoder.encode_wav_to_mp3(wav_filename, filename_input)
        mp3_size = os.path.getsize(filename_input)
        print(f"MP3 saved: {filename_input} ({mp3_size / 1024:.1f} KB)")
        os.remove(wav_filename)

    print(f"\n Done! File: {os.path.abspath(filename_input)}\n")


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
                print(f"\nMusic generation error: {e}")
            except Exception as e:
                print(f"\nUnexpected error: {e}")
                print("   Please try again or contact support.")
        
        elif choice == '2':
            print("\n" + display_genres())
        
        elif choice == '3':
            print("\nGoodbye! Thank you for using Music Generator.")
            sys.exit(0)
        
        else:
            print("\nInvalid option. Please enter 1, 2, or 3.\n")


if __name__ == "__main__":
    main()