"""
Audio renderer: mixes lead, bass, and drums tracks into one waveform.
"""

import numpy as np
from scipy.io import wavfile
from typing import List, Dict, Tuple
from generator.melody import Note
from generator.instruments import (
    SineInstrument, TriangleInstrument, PadInstrument, AmbientPadInstrument,
    RhodesInstrument, VinylCrackleInstrument, BassInstrument,
    SawInstrument, GuitarInstrument, KickInstrument, SnareInstrument,
    HiHatInstrument, RestInstrument, SAMPLE_RATE
)
from generator.presets import InstrumentType
from generator.exceptions import FileWriteException, AudioGenerationException


class AudioRenderer:
    def __init__(self):
        self.instruments = {
            InstrumentType.SINE: SineInstrument(),
            InstrumentType.TRIANGLE: TriangleInstrument(),
            InstrumentType.PAD: PadInstrument(),
            InstrumentType.AMBIENT_PAD: AmbientPadInstrument(),
            InstrumentType.RHODES: RhodesInstrument(),
            InstrumentType.BASS: BassInstrument(),
            InstrumentType.SAW: SawInstrument(),
            InstrumentType.GUITAR: GuitarInstrument(),
            InstrumentType.KICK: KickInstrument(),
            InstrumentType.SNARE: SnareInstrument(),
            InstrumentType.Hihat: HiHatInstrument(),
            InstrumentType.REST: RestInstrument(),
            InstrumentType.VINYL: VinylCrackleInstrument(),
        }
        self.track_levels = {
            InstrumentType.SINE: 0.5,
            InstrumentType.TRIANGLE: 0.55,
            InstrumentType.PAD: 0.35,
            InstrumentType.AMBIENT_PAD: 0.3,
            InstrumentType.RHODES: 0.5,       # ← было 0.7, стало тише
            InstrumentType.BASS: 0.45,        # ← было 0.35, стало громче (поддерживает)
            InstrumentType.SAW: 0.4,
            InstrumentType.GUITAR: 0.9,
            InstrumentType.KICK: 0.55,        # ← было 0.4, стало громче (ритм слышен)
            InstrumentType.SNARE: 0.45,
            InstrumentType.Hihat: 0.2,
            InstrumentType.REST: 0.0,
            InstrumentType.VINYL: 0.05,       # ← было 0.06, стало ещё тише
        }

    def render_note(self, note: Note) -> np.ndarray:
        if note.instrument not in self.instruments:
            raise AudioGenerationException(
                f"Unknown instrument: {note.instrument}", "instrument", note.instrument
            )
        inst = self.instruments[note.instrument]
        samples = inst.generate(note.duration_sec, note.frequency if note.frequency > 0 else 100.0)
        level = self.track_levels.get(note.instrument, 0.5)
        return samples * note.velocity * level

    def render_track(self, notes: List[Note]) -> np.ndarray:
        """Render a sequential track."""
        if not notes:
            return np.zeros(0, dtype=np.float32)
        rendered = [self.render_note(n) for n in notes]
        return np.concatenate(rendered)

    def render_drums(self, events: List[Tuple[float, InstrumentType]],
                     total_duration: float) -> np.ndarray:
        """Render drum events placed at specific times."""
        total_samples = int(total_duration * SAMPLE_RATE)
        output = np.zeros(total_samples, dtype=np.float32)

        for start_time, inst_type in events:
            inst = self.instruments.get(inst_type)
            if inst is None:
                continue
            duration = 0.15 if inst_type == InstrumentType.Hihat else 0.3
            samples = inst.generate(duration, 100.0)
            level = self.track_levels.get(inst_type, 0.5)
            samples *= level

            start_idx = int(start_time * SAMPLE_RATE)
            end_idx = min(start_idx + len(samples), total_samples)
            if start_idx < total_samples:
                output[start_idx:end_idx] += samples[:end_idx - start_idx]

        return output

    def add_reverb(self, audio: np.ndarray, mix: float = 0.25) -> np.ndarray:
        """Simple reverb."""
        if len(audio) == 0:
            return audio
        delay1 = int(0.08 * SAMPLE_RATE)
        delay2 = int(0.15 * SAMPLE_RATE)
        wet = np.zeros_like(audio)
        if delay1 < len(audio):
            wet[delay1:] += audio[:-delay1] * 0.5
        if delay2 < len(audio):
            wet[delay2:] += audio[:-delay2] * 0.3
        return audio * (1 - mix) + wet * mix

    def render_melody(self, tracks: Dict) -> np.ndarray:
        """Mix lead + bass + drums."""
        lead = self.render_track(tracks["lead"])
        bass = self.render_track(tracks["bass"])
        total_duration = max(
            sum(n.duration_sec for n in tracks["lead"]),
            sum(n.duration_sec for n in tracks["bass"])
        )
        drums = self.render_drums(tracks["drums"], total_duration)

        max_len = max(len(lead), len(bass), len(drums))

        def pad(arr):
            if len(arr) < max_len:
                return np.concatenate([arr, np.zeros(max_len - len(arr), dtype=np.float32)])
            return arr[:max_len]

        mixed = pad(lead) + pad(bass) + pad(drums)

        # Add vinyl crackle for Lo-Fi
        if tracks.get("vinyl_crackle"):
            vinyl = VinylCrackleInstrument().generate(total_duration, 100.0)
            vinyl_padded = pad(vinyl)
            mixed += vinyl_padded

        kernel = np.ones(3) / 3
        mixed = np.convolve(mixed, kernel, mode='same')

        mixed = self.add_reverb(mixed, mix=0.2)

        max_amp = np.max(np.abs(mixed))
        if max_amp > 0:
            mixed = mixed / max_amp * 0.75

        return mixed.astype(np.float32)

    def save_to_wav(self, audio: np.ndarray, file_path: str) -> None:
        try:
            audio_int16 = (audio * 32767).astype(np.int16)
            wavfile.write(file_path, SAMPLE_RATE, audio_int16)
        except Exception as e:
            raise FileWriteException(file_path, str(e))

    def render_and_save(self, tracks: Dict, output_path: str) -> Dict:
        audio = self.render_melody(tracks)
        self.save_to_wav(audio, output_path)
        return {
            "output_file": output_path,
            "duration_sec": len(audio) / SAMPLE_RATE,
            "sample_count": len(audio),
            "sample_rate": SAMPLE_RATE
        }