"""
Audio instrument synthesis.
"""

import numpy as np
from abc import ABC, abstractmethod
from generator.presets import InstrumentType

SAMPLE_RATE = 44100


class Instrument(ABC):
    """Base class for instruments."""
    
    @abstractmethod
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        pass


class LeadInstrument(Instrument):
    """Main melody instrument - soft piano-like sound."""
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0 or frequency <= 0:
            return np.array([], dtype=np.float32)
        
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        
        # Simple piano-like sound with harmonics
        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 6):
            samples += (1.0 / n) * np.sin(2 * np.pi * frequency * n * t)
        
        # ADSR envelope
        attack = int(0.01 * SAMPLE_RATE)
        release = int(0.1 * SAMPLE_RATE)
        
        if attack > 0:
            samples[:attack] *= np.linspace(0, 1, attack)
        if release > 0 and release < num_samples:
            samples[-release:] *= np.linspace(1, 0, release)
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class BassInstrument(Instrument):
    """Bass instrument - deep, simple sound."""
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0 or frequency <= 0:
            return np.array([], dtype=np.float32)
        
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        
        # Simple sine wave with 2nd harmonic
        samples = np.sin(2 * np.pi * frequency * t)
        samples += 0.3 * np.sin(2 * np.pi * frequency * 2 * t)
        
        # Smooth envelope
        attack = int(0.02 * SAMPLE_RATE)
        release = int(0.15 * SAMPLE_RATE)
        
        if attack > 0:
            samples[:attack] *= np.linspace(0, 1, attack)
        if release > 0 and release < num_samples:
            samples[-release:] *= np.linspace(1, 0, release)
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class KickInstrument(Instrument):
    """Bass drum - low thud."""
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        duration_sec = min(duration_sec, 0.3)
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        
        # Frequency sweep from 150 Hz to 40 Hz
        freq = 150.0 - (110.0 * (t / duration_sec))
        phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        samples = np.sin(phase)
        
        # Quick decay
        samples *= np.exp(-10.0 * t)
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class SnareInstrument(Instrument):
    """Snare drum - noise burst."""
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        duration_sec = min(duration_sec, 0.2)
        num_samples = int(SAMPLE_RATE * duration_sec)
        
        # White noise
        samples = np.random.uniform(-1, 1, num_samples).astype(np.float32)
        
        # Quick decay
        samples *= np.exp(-15.0 * np.linspace(0, duration_sec, num_samples))
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class HiHatInstrument(Instrument):
    """Hi-hat cymbal - short high noise."""
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        duration_sec = min(duration_sec, 0.1)
        num_samples = int(SAMPLE_RATE * duration_sec)
        
        # High-pass noise
        samples = np.random.uniform(-1, 1, num_samples).astype(np.float32)
        
        # Very quick decay
        samples *= np.exp(-30.0 * np.linspace(0, duration_sec, num_samples))
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class RestInstrument(Instrument):
    """Silence."""
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        return np.zeros(int(SAMPLE_RATE * duration_sec), dtype=np.float32)

class GuitarInstrument(Instrument):
    """
    Acoustic guitar - soft plucked string sound.
    Sounds like someone gently plucking guitar strings.
    """
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0 or frequency <= 0:
            return np.array([], dtype=np.float32)
        
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        
        # Plucked string = fundamental + harmonics that decay faster for higher ones
        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 8):
            if frequency * n > SAMPLE_RATE / 2:
                break
            # Higher harmonics decay faster (like real strings)
            decay_rate = 2.0 + n * 0.8
            harmonic = np.sin(2 * np.pi * frequency * n * t)
            harmonic *= np.exp(-decay_rate * t)
            samples += harmonic / n
        
        # Pick attack - small noise at the start (like finger touching string)
        pick_len = int(0.003 * SAMPLE_RATE)
        if pick_len > 0 and pick_len < num_samples:
            pick = np.random.uniform(-0.15, 0.15, pick_len).astype(np.float32)
            pick *= np.linspace(1, 0, pick_len)
            samples[:pick_len] += pick
        
        # Gentle release at the end
        release = int(0.05 * SAMPLE_RATE)
        if release > 0 and release < num_samples:
            samples[-release:] *= np.linspace(1, 0, release)
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class BellInstrument(Instrument):
    """
    Bell/chime - bright, short, ringing sound.
    Like a little bell "ding".
    """
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0 or frequency <= 0:
            return np.array([], dtype=np.float32)
        
        # Bells are short - cap at 1.5 seconds
        duration_sec = min(duration_sec, 1.5)
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        
        # Bell has inharmonic partials (not simple multiples)
        # This is what makes it sound like a real bell
        partials = [1.0, 2.76, 5.40, 8.93]  # inharmonic ratios
        amplitudes = [1.0, 0.6, 0.4, 0.25]
        decay_rates = [1.5, 2.5, 3.5, 4.5]  # higher partials die faster
        
        samples = np.zeros(num_samples, dtype=np.float32)
        for ratio, amp, decay in zip(partials, amplitudes, decay_rates):
            partial = np.sin(2 * np.pi * frequency * ratio * t)
            partial *= np.exp(-decay * t)
            samples += amp * partial
        
        # Quick attack
        attack = int(0.005 * SAMPLE_RATE)
        if attack > 0 and attack < num_samples:
            samples[:attack] *= np.linspace(0, 1, attack)
        
        return samples / (np.max(np.abs(samples)) + 1e-9)


class StringsInstrument(Instrument):
    """
    Violin-like pad - long, smooth, atmospheric background.
    Sounds like an orchestra holding a single note.
    """
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0 or frequency <= 0:
            return np.array([], dtype=np.float32)
        
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        
        # Strings = many harmonics with slow decay
        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 12):
            if frequency * n > SAMPLE_RATE / 2:
                break
            # Amplitude falls off slowly (rich sound)
            amp = 1.0 / (n ** 0.7)
            samples += amp * np.sin(2 * np.pi * frequency * n * t)
        
        # Slow vibrato (pitch wobble) - makes it sound alive
        vibrato_freq = 5.5  # Hz
        vibrato_depth = 0.004  # 0.4% pitch variation
        vibrato = np.sin(2 * np.pi * vibrato_freq * t) * vibrato_depth
        # Apply vibrato by shifting samples slightly
        shift = (vibrato * num_samples * 0.01).astype(np.int32)
        for i in range(num_samples):
            src = i + shift[i]
            if 0 <= src < num_samples:
                samples[i] = samples[src]
        
        # Very slow attack (fade in over 0.5 sec) and slow release
        attack = int(0.5 * SAMPLE_RATE)
        release = int(0.8 * SAMPLE_RATE)
        
        if attack > 0 and attack < num_samples:
            samples[:attack] *= np.linspace(0, 1, attack)
        if release > 0 and release < num_samples:
            samples[-release:] *= np.linspace(1, 0, release)
        
        return samples / (np.max(np.abs(samples)) + 1e-9)

INSTRUMENTS = {
    InstrumentType.LEAD: LeadInstrument(),
    InstrumentType.GUITAR: GuitarInstrument(),
    InstrumentType.BELL: BellInstrument(),
    InstrumentType.STRINGS: StringsInstrument(),
    InstrumentType.BASS: BassInstrument(),
    InstrumentType.KICK: KickInstrument(),
    InstrumentType.SNARE: SnareInstrument(),
    InstrumentType.HIHAT: HiHatInstrument(),
    InstrumentType.REST: RestInstrument(),
}