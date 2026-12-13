"""
Main entry point for Music Generator application.
Implements interactive console interface with regex-based input validation (Lab 2 connection).
"""

import re
import sys
import os
import random
import time
from typing import Optional

# Use SystemRandom for guaranteed unique melodies every run
# (regular random.seed() can produce duplicates on Windows due to low time resolution)
_rng = random.SystemRandom()
random.seed(int(time.time() * 1000000) ^ os.getpid())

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
def show_help():
    """Show usage help."""
    print("Usage:")
    print("  python main.py          - Console mode")
    print("  python main.py --gui    - GUI mode")
    print("  python main.py --help   - Show this help")
    print()


def main_console():
    """Console mode (original functionality)."""
    # ... (весь твой существующий код main.py) ...
    # Оставь весь код из main.py как есть, просто оберни его в функцию main_console()


def main_gui():
    """GUI mode."""
    from gui import main as gui_main
    gui_main()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--gui":
            main_gui()
        elif sys.argv[1] == "--help":
            show_help()
        else:
            print(f"Unknown option: {sys.argv[1]}")
            show_help()
            sys.exit(1)
    else:
        # Default to console mode
        main_console()

class InputValidator:
    """Validates user input using regular expressions (Lab 2 connection)."""

    @staticmethod
    def validate_genre(genre_input: str, available_genres: list) -> Optional[str]:
        pattern = r'^[a-zA-Z]+$'
        if not re.match(pattern, genre_input.strip()):
            return None
        genre_lower = genre_input.strip().lower()
        if genre_lower not in available_genres:
            return None
        return genre_lower

    @staticmethod
    def validate_filename(filename: str) -> bool:
        pattern = r'^[a-zA-Z0-9_-]+\.(wav|mp3)$'
        return bool(re.match(pattern, filename.strip()))

    @staticmethod
    def validate_yes_no(answer: str) -> Optional[bool]:
        pattern = r'^(yes|no|y|n)$'
        if not re.match(pattern, answer.strip().lower()):
            return None
        return answer.strip().lower() in ['yes', 'y']


def display_welcome():
    print("=" * 60)
    print("MUSIC GENERATOR")
    print("=" * 60)
    print("Algorithmic music generation service")
    print("Coursework for 'Programming Technologies' discipline")
    print("=" * 60)
    print()


def display_menu():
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

    # DEBUG: print progressions so you can see they differ
    if hasattr(melody_generator, 'lofi_prog1'):
        print(f"DEBUG progression 1: {melody_generator.lofi_prog1}")
        print(f"DEBUG progression 2: {melody_generator.lofi_prog2}")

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

    print(f"\nDone! File: {os.path.abspath(filename_input)}\n")


def main():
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
                print("   Please try again.")

        elif choice == '2':
            print("\n" + display_genres())

        elif choice == '3':
            print("\nGoodbye! Thank you for using Music Generator.")
            sys.exit(0)

        else:
            print("\nInvalid option. Please enter 1, 2, or 3.\n")


if __name__ == "__main__":
    main()