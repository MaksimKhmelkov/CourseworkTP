"""
Audio instrument synthesis using NumPy.
Generates musical sounds with harmonics, ADSR envelopes, and different timbres.
"""

import numpy as np
from abc import ABC, abstractmethod
from generator.exceptions import AudioGenerationException

SAMPLE_RATE = 44100


def adsr_envelope(num_samples: int, sample_rate: int,
                  attack: float = 0.02, decay: float = 0.1,
                  sustain: float = 0.7, release: float = 0.3) -> np.ndarray:
    """
    Generate a full ADSR envelope.
    attack -> decay -> sustain -> release
    """
    attack_samples = int(attack * sample_rate)
    decay_samples = int(decay * sample_rate)
    release_samples = int(release * sample_rate)
    sustain_samples = max(0, num_samples - attack_samples - decay_samples - release_samples)

    envelope = np.zeros(num_samples, dtype=np.float32)

    idx = 0
    # Attack: 0 -> 1
    if attack_samples > 0:
        n = min(attack_samples, num_samples)
        envelope[:n] = np.linspace(0, 1, n, dtype=np.float32) ** 2
        idx = n

    # Decay: 1 -> sustain
    if decay_samples > 0 and idx < num_samples:
        n = min(decay_samples, num_samples - idx)
        envelope[idx:idx + n] = np.linspace(1, sustain, n, dtype=np.float32)
        idx += n

    # Sustain: hold
    if sustain_samples > 0 and idx < num_samples:
        n = min(sustain_samples, num_samples - idx)
        envelope[idx:idx + n] = sustain
        idx += n

    # Release: sustain -> 0
    if release_samples > 0 and idx < num_samples:
        n = num_samples - idx
        envelope[idx:] = np.linspace(envelope[idx - 1] if idx > 0 else sustain, 0, n, dtype=np.float32) ** 2

    return envelope


def apply_lowpass(samples: np.ndarray, cutoff_ratio: float = 0.3) -> np.ndarray:
    """
    Simple one-pole low-pass filter to soften the sound.
    cutoff_ratio: 0.0 (dull) to 1.0 (bright).
    """
    alpha = cutoff_ratio
    filtered = np.zeros_like(samples)
    filtered[0] = samples[0]
    for i in range(1, len(samples)):
        filtered[i] = alpha * samples[i] + (1 - alpha) * filtered[i - 1]
    return filtered


class Instrument(ABC):
    """Base abstract class for all audio instruments."""

    @abstractmethod
    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        pass


class SineInstrument(Instrument):
    """Pure sine wave. Kept for testing, but not used for melodies anymore."""

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)
        samples = np.sin(2 * np.pi * frequency * t).astype(np.float32)
        samples *= adsr_envelope(num_samples, SAMPLE_RATE)
        return samples


class TriangleInstrument(Instrument):
    """
    Triangle wave with harmonics. Soft, flute-like sound.
    Perfect for Calm genre.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # Triangle wave = sum of odd harmonics with 1/n^2 amplitude
        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 8, 2):  # 1, 3, 5, 7
            if frequency * n > SAMPLE_RATE / 2:
                break
            sign = 1 if (n - 1) // 2 % 2 == 0 else -1
            samples += sign * (1 / (n ** 2)) * np.sin(2 * np.pi * frequency * n * t)

        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.08, decay=0.15, sustain=0.75, release=0.4
        )
        return samples / np.max(np.abs(samples) + 1e-9)


class PadInstrument(Instrument):
    """
    Warm pad sound with slow attack and long release.
    Creates atmosphere for Calm and Lo-Fi.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # Detuned oscillators for "warmth"
        detune = 0.3  # cents
        samples = np.zeros(num_samples, dtype=np.float32)
        for det in [-detune, 0, detune]:
            f_det = frequency * (2 ** (det / 1200))
            samples += np.sin(2 * np.pi * f_det * t)
            # Add 2nd harmonic softly
            samples += 0.3 * np.sin(2 * np.pi * f_det * 2 * t)

        samples /= 3.0

        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.5, decay=0.3, sustain=0.6, release=0.8
        )
        return samples / np.max(np.abs(samples) + 1e-9)


class BassInstrument(Instrument):
    """
    Deep bass with fundamental + 2nd harmonic.
    Gives weight to Rock and Lo-Fi.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # Bass = fundamental + weak 2nd harmonic
        samples = np.sin(2 * np.pi * frequency * t)
        samples += 0.4 * np.sin(2 * np.pi * frequency * 2 * t)
        samples += 0.15 * np.sin(2 * np.pi * frequency * 3 * t)

        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.01, decay=0.1, sustain=0.8, release=0.2
        )
        return samples / np.max(np.abs(samples) + 1e-9)


class SawInstrument(Instrument):
    """
    Sawtooth wave — bright, aggressive. Good for Rock lead.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # Sawtooth via additive synthesis (limit harmonics to avoid aliasing)
        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 10):
            if frequency * n > SAMPLE_RATE / 2:
                break
            samples += (1 / n) * np.sin(2 * np.pi * frequency * n * t)

        # Soften high frequencies
        samples = apply_lowpass(samples, cutoff_ratio=0.4)

        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.01, decay=0.05, sustain=0.7, release=0.15
        )
        return samples / np.max(np.abs(samples) + 1e-9)


class KickInstrument(Instrument):
    """Kick drum with pitch sweep and exponential decay."""

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)

        duration_sec = min(duration_sec, 0.4)
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        freq_envelope = 150.0 - (110.0 * (t / duration_sec))
        freq_envelope = np.maximum(freq_envelope, 40.0)

        phase = 2 * np.pi * np.cumsum(freq_envelope) / SAMPLE_RATE
        samples = np.sin(phase).astype(np.float32)

        # Soft click at the start
        click_len = int(0.005 * SAMPLE_RATE)
        if click_len > 0:
            samples[:click_len] += np.random.uniform(-0.3, 0.3, click_len)

        amp_envelope = np.exp(-12.0 * t)
        samples *= amp_envelope
        return samples / (np.max(np.abs(samples)) + 1e-9)


class SnareInstrument(Instrument):
    """Snare drum: noise burst + tonal component."""

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)

        duration_sec = min(duration_sec, 0.3)
        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # Tonal part (180 Hz)
        tone = np.sin(2 * np.pi * 180 * t).astype(np.float32)
        # Noise part
        noise = np.random.uniform(-1, 1, num_samples).astype(np.float32)
        # High-pass noise by subtracting lowpass version
        noise_hp = noise - apply_lowpass(noise, cutoff_ratio=0.2)

        samples = 0.4 * tone + 0.6 * noise_hp
        samples *= np.exp(-8.0 * t)
        return samples / (np.max(np.abs(samples)) + 1e-9)


class HiHatInstrument(Instrument):
    """Hi-hat: short high-frequency noise burst."""

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)

        duration_sec = min(duration_sec, 0.15)
        num_samples = int(SAMPLE_RATE * duration_sec)

        noise = np.random.uniform(-1, 1, num_samples).astype(np.float32)
        # Emphasize high frequencies
        lp = apply_lowpass(noise, cutoff_ratio=0.3)
        hp = noise - lp

        hp *= np.exp(-25.0 * np.linspace(0, duration_sec, num_samples))
        return hp / (np.max(np.abs(hp)) + 1e-9)


class RestInstrument(Instrument):
    """Silence — used for pauses in melodies."""

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        return np.zeros(int(SAMPLE_RATE * duration_sec), dtype=np.float32)

class GuitarInstrument(Instrument):
    """
    Electric guitar-like sound.
    Features: pick noise, harmonics, slight distortion, vibrato.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # 1. Fundamental + odd harmonics (like a plucked string)
        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 9):
            if frequency * n > SAMPLE_RATE / 2:
                break
            # Odd harmonics stronger, even weaker
            amplitude = 1.0 / n if n % 2 == 1 else 0.3 / n
            samples += amplitude * np.sin(2 * np.pi * frequency * n * t)

        # 2. Pick noise at the very beginning (first 5ms)
        pick_len = int(0.005 * SAMPLE_RATE)
        if pick_len > 0 and pick_len < num_samples:
            noise = np.random.uniform(-0.5, 0.5, pick_len).astype(np.float32)
            # High-pass the noise
            noise = noise - apply_lowpass(noise, cutoff_ratio=0.2)
            samples[:pick_len] += noise * 0.3

        # 3. Light vibrato (pitch wobble) — subtle frequency modulation
        vibrato_freq = 5.0  # Hz
        vibrato_depth = 0.003  # very subtle
        vibrato = np.sin(2 * np.pi * vibrato_freq * t) * vibrato_depth
        # Apply vibrato by slightly shifting phase
        phase_shift = np.cumsum(vibrato)
        samples = np.roll(samples, int(np.mean(phase_shift) * num_samples))

        # 4. Light distortion (soft clipping) — characteristic of electric guitar
        # This "squares off" the peaks, adding harmonics
        distortion_amount = 1.5
        samples = np.tanh(samples * distortion_amount)

        # 5. ADSR envelope — fast attack, medium decay, sustain, release
        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.005,   # very fast (pick)
            decay=0.15,
            sustain=0.5,
            release=0.2
        )

        # 6. Soften high frequencies (guitar amp simulation)
        samples = apply_lowpass(samples, cutoff_ratio=0.5)

        # Normalize
        max_amp = np.max(np.abs(samples))
        if max_amp > 0:
            samples = samples / max_amp

        return samples.astype(np.float32)