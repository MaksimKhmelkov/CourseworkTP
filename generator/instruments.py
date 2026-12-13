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
    """
    attack_samples = int(attack * sample_rate)
    decay_samples = int(decay * sample_rate)
    release_samples = int(release * sample_rate)
    sustain_samples = max(0, num_samples - attack_samples - decay_samples - release_samples)

    envelope = np.zeros(num_samples, dtype=np.float32)

    idx = 0
    if attack_samples > 0:
        n = min(attack_samples, num_samples)
        envelope[:n] = np.linspace(0, 1, n, dtype=np.float32) ** 2
        idx = n

    if decay_samples > 0 and idx < num_samples:
        n = min(decay_samples, num_samples - idx)
        envelope[idx:idx + n] = np.linspace(1, sustain, n, dtype=np.float32)
        idx += n

    if sustain_samples > 0 and idx < num_samples:
        n = min(sustain_samples, num_samples - idx)
        envelope[idx:idx + n] = sustain
        idx += n

    if release_samples > 0 and idx < num_samples:
        n = num_samples - idx
        envelope[idx:] = np.linspace(envelope[idx - 1] if idx > 0 else sustain, 0, n, dtype=np.float32) ** 2

    return envelope


def apply_lowpass(samples: np.ndarray, cutoff_ratio: float = 0.3) -> np.ndarray:
    """
    Simple one-pole low-pass filter.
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
    """Pure sine wave."""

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

        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 8, 2):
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
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        detune = 0.3
        samples = np.zeros(num_samples, dtype=np.float32)
        for det in [-detune, 0, detune]:
            f_det = frequency * (2 ** (det / 1200))
            samples += np.sin(2 * np.pi * f_det * t)
            samples += 0.3 * np.sin(2 * np.pi * f_det * 2 * t)

        samples /= 3.0

        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.5, decay=0.3, sustain=0.6, release=0.8
        )
        return samples / np.max(np.abs(samples) + 1e-9)


class BassInstrument(Instrument):
    """
    Deep bass with fundamental + harmonics.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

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
    Sawtooth wave — bright, aggressive.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        samples = np.zeros(num_samples, dtype=np.float32)
        for n in range(1, 10):
            if frequency * n > SAMPLE_RATE / 2:
                break
            samples += (1 / n) * np.sin(2 * np.pi * frequency * n * t)

        samples = apply_lowpass(samples, cutoff_ratio=0.4)

        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.01, decay=0.05, sustain=0.7, release=0.15
        )
        return samples / np.max(np.abs(samples) + 1e-9)


class GuitarInstrument(Instrument):
    """
    Electric guitar with power chords and palm-muting.
    Sounds like a rock rhythm guitar.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # POWER CHORD: root + fifth + octave
        root = frequency
        fifth = frequency * (2 ** (7 / 12))
        octave = frequency * 2

        samples = np.zeros(num_samples, dtype=np.float32)

        for f in [root, fifth, octave]:
            if f * 8 > SAMPLE_RATE / 2:
                continue
            samples += 1.0 * np.sin(2 * np.pi * f * t)
            samples += 0.7 * np.sin(2 * np.pi * f * 2 * t)
            samples += 0.5 * np.sin(2 * np.pi * f * 3 * t)
            samples += 0.3 * np.sin(2 * np.pi * f * 4 * t)
            samples += 0.2 * np.sin(2 * np.pi * f * 5 * t)

        samples /= 3.0

        # HEAVY DISTORTION
        gain = 4.0
        samples = np.tanh(samples * gain)
        samples += 0.1 * np.tanh(samples * 2)

        # PICK ATTACK
        attack_len = int(0.002 * SAMPLE_RATE)
        if attack_len > 0 and attack_len < num_samples:
            click = np.random.uniform(-0.4, 0.4, attack_len).astype(np.float32)
            samples[:attack_len] += click

        # PALM-MUTING envelope
        envelope = np.zeros(num_samples, dtype=np.float32)
        attack_n = min(int(0.003 * SAMPLE_RATE), num_samples)
        decay_n = min(int(0.08 * SAMPLE_RATE), num_samples - attack_n)
        sustain_level = 0.4
        release_n = min(int(0.05 * SAMPLE_RATE), num_samples - attack_n - decay_n)

        if attack_n > 0:
            envelope[:attack_n] = np.linspace(0, 1, attack_n)
        if decay_n > 0:
            envelope[attack_n:attack_n + decay_n] = np.linspace(1, sustain_level, decay_n)
        sustain_start = attack_n + decay_n
        sustain_end = num_samples - release_n
        if sustain_end > sustain_start:
            envelope[sustain_start:sustain_end] = sustain_level
        if release_n > 0 and sustain_end < num_samples:
            envelope[sustain_end:] = np.linspace(sustain_level, 0, num_samples - sustain_end)

        samples *= envelope

        samples = apply_lowpass(samples, cutoff_ratio=0.85)

        max_amp = np.max(np.abs(samples))
        if max_amp > 0:
            samples = samples / max_amp

        return samples.astype(np.float32)

class AmbientPadInstrument(Instrument):
    """
    Very soft, airy pad for Calm/Ambient music.
    Slow attack, long release, detuned oscillators for "shimmer".
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # Multiple detuned oscillators for "shimmer" effect
        samples = np.zeros(num_samples, dtype=np.float32)
        detunes = [-5, -2, 0, 2, 5]  # cents
        for det in detunes:
            f_det = frequency * (2 ** (det / 1200))
            # Fundamental + soft harmonics
            samples += 0.4 * np.sin(2 * np.pi * f_det * t)
            samples += 0.15 * np.sin(2 * np.pi * f_det * 2 * t)
            samples += 0.05 * np.sin(2 * np.pi * f_det * 3 * t)

        samples /= len(detunes)

        # Very slow attack, very long release
        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=1.5,    # 1.5 seconds to fade in!
            decay=0.5,
            sustain=0.5,
            release=2.0    # 2 seconds to fade out
        )

        # Soften everything
        samples = apply_lowpass(samples, cutoff_ratio=0.4)

        # Normalize
        max_amp = np.max(np.abs(samples))
        if max_amp > 0:
            samples = samples / max_amp * 0.6  # Keep it quiet

        return samples.astype(np.float32)


class RhodesInstrument(Instrument):
    """
    Lo-Fi Rhodes electric piano.
    Features: wow & flutter (pitch wobble), tape saturation,
    bell-like attack, warm lowpass.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        if frequency <= 0:
            raise AudioGenerationException("Frequency must be positive", "frequency", frequency)

        num_samples = int(SAMPLE_RATE * duration_sec)
        t = np.linspace(0, duration_sec, num_samples, endpoint=False)

        # 1. WOW & FLUTTER: slow pitch wobble (like tape/vinyl)
        # Wow: slow (~0.5 Hz), larger depth
        # Flutter: faster (~7 Hz), smaller depth
        wow_freq = 0.5
        wow_depth = 0.004  # 0.4% pitch variation
        flutter_freq = 7.0
        flutter_depth = 0.001  # 0.1% pitch variation

        pitch_modulation = (
            1.0
            + wow_depth * np.sin(2 * np.pi * wow_freq * t)
            + flutter_depth * np.sin(2 * np.pi * flutter_freq * t)
        )

        # Apply pitch modulation by integrating frequency
        modulated_freq = frequency * pitch_modulation
        phase = 2 * np.pi * np.cumsum(modulated_freq) / SAMPLE_RATE

        # 2. RHODES HARMONIC STRUCTURE
        # Rhodes has: fundamental + strong 2nd + weak higher harmonics
        # Plus a "bell" component at ~4x frequency (metallic tine sound)
        samples = (
            1.0 * np.sin(phase)
            + 0.4 * np.sin(2 * phase)
            + 0.15 * np.sin(3 * phase)
            + 0.08 * np.sin(4 * phase)
            + 0.05 * np.sin(6 * phase)
        )

        # 3. BELL ATTACK — metallic "ding" at the start (first 80ms)
        bell_len = int(0.08 * SAMPLE_RATE)
        if bell_len > 0 and bell_len < num_samples:
            bell_freq = frequency * 4.2  # Slightly inharmonic (characteristic of Rhodes)
            bell = np.sin(2 * np.pi * bell_freq * t[:bell_len])
            bell *= np.exp(-40 * t[:bell_len])  # Fast decay
            samples[:bell_len] += 0.25 * bell

        # 4. ADSR — soft attack, long sustain, slow release
        samples *= adsr_envelope(
            num_samples, SAMPLE_RATE,
            attack=0.02,
            decay=0.4,
            sustain=0.5,
            release=0.6
        )

        # 5. TAPE SATURATION — soft distortion (tanh with low gain)
        # This adds warmth and "vintage" feel
        samples = np.tanh(samples * 1.3)

        # 6. WARM LOWPASS — remove digital harshness
        samples = apply_lowpass(samples, cutoff_ratio=0.55)

        # 7. Normalize
        max_amp = np.max(np.abs(samples))
        if max_amp > 0:
            samples = samples / max_amp

        return samples.astype(np.float32)


class VinylCrackleInstrument(Instrument):
    """
    Vinyl record noise - for Lo-Fi vintage feel.
    """

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)

        num_samples = int(SAMPLE_RATE * duration_sec)
        
        # Random noise
        noise = np.random.uniform(-0.1, 0.1, num_samples).astype(np.float32)
        
        # Add occasional "pops" and "clicks"
        pop_rate = int(SAMPLE_RATE * 0.5)  # ~2 pops per second
        for i in range(0, num_samples, pop_rate):
            if np.random.random() < 0.3:  # 30% chance of pop
                pop_len = int(0.002 * SAMPLE_RATE)
                if i + pop_len < num_samples:
                    noise[i:i+pop_len] += np.random.uniform(-0.5, 0.5, pop_len)

        # Lowpass to make it sound like vinyl (not harsh)
        noise = apply_lowpass(noise, cutoff_ratio=0.3)

        return noise * 0.15  # Keep it subtle
    
class KickInstrument(Instrument):
    """Kick drum with pitch sweep."""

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

        tone = np.sin(2 * np.pi * 180 * t).astype(np.float32)
        noise = np.random.uniform(-1, 1, num_samples).astype(np.float32)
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
        lp = apply_lowpass(noise, cutoff_ratio=0.3)
        hp = noise - lp

        hp *= np.exp(-25.0 * np.linspace(0, duration_sec, num_samples))
        return hp / (np.max(np.abs(hp)) + 1e-9)


class RestInstrument(Instrument):
    """Silence."""

    def generate(self, duration_sec: float, frequency: float) -> np.ndarray:
        if duration_sec <= 0:
            raise AudioGenerationException("Duration must be positive", "duration_sec", duration_sec)
        return np.zeros(int(SAMPLE_RATE * duration_sec), dtype=np.float32)
