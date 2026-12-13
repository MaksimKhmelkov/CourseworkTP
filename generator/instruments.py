"""
Audio instrument synthesis using NumPy.
Generates raw audio waves (PCM samples) for different instruments.
"""

import numpy as np
from abc import ABC, abstractmethod
from generator.exceptions import AudioGenerationException

# Standard audio sample rate (CD quality)
SAMPLE_RATE = 44100


class Instrument(ABC):
    """Base abstract class for all audio instruments."""
    
    @abstractmethod
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        """
        Generate audio samples for the instrument.
        
        Args:
            duration_sec: Duration of the sound in seconds.
            frequency: Base frequency in Hz.
            
        Returns:
            NumPy array of float32 samples (values between -1.0 and 1.0).
        """
        pass


class SineInstrument(Instrument):
    """
    Generates a sine wave with a simple ADSR envelope.
    Used for melodic sounds and pads.
    """
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)
            
        # Create time array
        t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), endpoint=False)
        
        # Generate raw sine wave: sin(2 * pi * f * t)
        samples = np.sin(2 * np.pi * frequency * t).astype(np.float32)
        
        # Apply simple ADSR envelope to avoid clicking at start/end
        # Attack: 0.01s, Release: 0.05s
        attack_samples = int(0.01 * SAMPLE_RATE)
        release_samples = int(0.05 * SAMPLE_RATE)
        
        # Attack phase (fade in)
        if attack_samples > 0 and attack_samples < len(samples):
            samples[:attack_samples] *= np.linspace(0, 1, attack_samples)
            
        # Release phase (fade out)
        if release_samples > 0 and release_samples < len(samples):
            samples[-release_samples:] *= np.linspace(1, 0, release_samples)
            
        return samples


class KickInstrument(Instrument):
    """
    Generates a kick drum sound.
    Uses a pitch envelope (frequency drops rapidly) and exponential amplitude decay.
    """
    
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
            
        # Kick drums are short, usually max 0.5 seconds
        duration_sec = min(duration_sec, 0.5)
        
        t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), endpoint=False)
        
        # Pitch envelope: frequency drops from 150Hz to 40Hz
        # This gives the characteristic "thump" of a kick drum
        freq_envelope = 150.0 - (110.0 * (t / duration_sec))
        freq_envelope = np.maximum(freq_envelope, 40.0) # Clamp minimum frequency
        
        # Generate wave with changing frequency
        # We use cumulative sum of frequency for accurate phase
        phase = 2 * np.pi * np.cumsum(freq_envelope) / SAMPLE_RATE
        samples = np.sin(phase).astype(np.float32)
        
        # Amplitude envelope: exponential decay
        # Fast decay makes it sound punchy
        amp_envelope = np.exp(-10.0 * t)
        
        samples *= amp_envelope
        return samples