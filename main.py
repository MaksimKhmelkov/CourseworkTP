"""
Main entry point for Music Generator.
"""

import sys
import os
import random
import time
from generator.presets import DEFAULT_SETTINGS
from generator.melody import MelodyGenerator
from generator.renderer import AudioRenderer


def main():
    """Main function."""
    print("MUSIC GENERATOR")
    print()
    
    # Initialize random seed
    random.seed(time.time_ns() ^ os.getpid())
    
    # Get settings from user or use defaults
    settings = DEFAULT_SETTINGS.copy()
    
    print("Default settings:")
    for key, value in settings.items():
        print(f"  {key}: {value}")
    print()
    
    # Ask if user wants to change settings
    change = input("Change settings? (y/n): ").strip().lower()
    if change == 'y':
        try:
            settings["bpm"] = int(input(f"BPM [{settings['bpm']}]: ") or settings["bpm"])
            settings["alpha"] = float(input(f"Alpha [{settings['alpha']}]: ") or settings["alpha"])
            settings["duration_sec"] = float(input(f"Duration [{settings['duration_sec']}]: ") or settings["duration_sec"])
        except ValueError:
            print("Invalid input, using defaults")
    
    print()
    print("Generating composition...")
    
    # Generate melody
    generator = MelodyGenerator(settings)
    composition = generator.generate()
    
    print(f"Generated {len(composition['melody'])} melody notes")
    print(f"Generated {len(composition['bass'])} bass notes")
    print(f"Generated {len(composition['drums'])} drum events")
    print(f"Total beats: {composition['total_beats']}")
    print(f"Duration: {composition['duration_sec']:.1f} seconds")
    print()
    
    # Render and save
    output_file = "output.wav"
    renderer = AudioRenderer()
    stats = renderer.render_and_save(composition, output_file)
    
    print(f"Saved to: {stats['output_file']}")
    print(f"Duration: {stats['duration_sec']:.2f} seconds")
    print(f"Samples: {stats['sample_count']}")
    print()
    print("Done!")


if __name__ == "__main__":
    main()