"""
Diagnostic: check if random actually produces different values.
"""

import random
import time
import os

print(f"PID: {os.getpid()}")
print(f"Time ns: {time.time_ns()}")
print(f"random.getstate() seed sample: {random.random()}")
print(f"random.getstate() seed sample: {random.random()}")

# Test with SystemRandom (uses OS entropy, always different)
sys_rand = random.SystemRandom()
print(f"\nSystemRandom test:")
for i in range(5):
    print(f"  {sys_rand.choice([10, 20, 30, 40, 50, 60])}")

# Test if MelodyGenerator produces different progressions
from generator.presets import get_genre
from generator.melody import MelodyGenerator

print("\nMelodyGenerator progressions:")
for i in range(3):
    genre = get_genre("lofi")
    gen = MelodyGenerator(genre)
    print(f"  Run {i+1}: prog1={gen.lofi_prog1}, prog2={gen.lofi_prog2}")