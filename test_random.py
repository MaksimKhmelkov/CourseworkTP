"""
Quick test to verify random seed produces different melodies.
"""

import random
import time
import os

random.seed(time.time_ns() ^ (os.getpid() * 1000003))

from generator.presets import get_genre
from generator.melody import MelodyGenerator

print("Generating 3 melodies in 'lofi' genre and comparing first notes:\n")

for i in range(3):
    genre = get_genre("lofi")
    gen = MelodyGenerator(genre)
    tracks = gen.generate_melody(target_duration_sec=20.0)
    first_note = tracks["lead"][0] if tracks["lead"] else None
    print(f"  Melody {i+1}: first note = {first_note}")
    time.sleep(0.01)  # small delay to ensure different seed

print("\nIf all 3 first notes are different — random works!")