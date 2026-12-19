"""
Audio renderer - mixes tracks and saves to WAV.
"""

import numpy as np
from scipy.io import wavfile
from typing import List, Dict, Tuple
from generator.melody import Note
from generator.instruments import INSTRUMENTS, SAMPLE_RATE
from generator.presets import InstrumentType


class AudioRenderer:
    """Renders melody to audio and saves to WAV."""
    
    def render_note(self, note: Note) -> np.ndarray:
        """Render single note to audio samples."""
        if note.instrument not in INSTRUMENTS:
            return np.array([], dtype=np.float32)
        
        instrument = INSTRUMENTS[note.instrument]
        samples = instrument.generate(note.duration, note.frequency)
        return samples * note.velocity
    
    def render_track(self, notes: List[Note]) -> np.ndarray:
        """Render sequential track (notes one after another)."""
        if not notes:
            return np.array([], dtype=np.float32)
        
        rendered = [self.render_note(n) for n in notes]
        return np.concatenate(rendered)
    
    def render_drums(self, events: List[Tuple[float, InstrumentType]], 
                     total_duration: float) -> np.ndarray:
        """Render drum events at specific times."""
        total_samples = int(total_duration * SAMPLE_RATE)
        output = np.zeros(total_samples, dtype=np.float32)
        
        for start_time, inst_type in events:
            if inst_type not in INSTRUMENTS:
                continue
            
            instrument = INSTRUMENTS[inst_type]
            duration = 0.2 if inst_type == InstrumentType.KICK else 0.1
            samples = instrument.generate(duration, 100.0)
            
            start_idx = int(start_time * SAMPLE_RATE)
            end_idx = min(start_idx + len(samples), total_samples)
            
            if start_idx < total_samples:
                output[start_idx:end_idx] += samples[:end_idx - start_idx]
        
        return output
    
    def render_composition(self, composition: Dict) -> np.ndarray:
        """
        Render complete composition (melody + bass + drums).
        
        Args:
            composition: Dictionary from MelodyGenerator.generate()
            
        Returns:
            Mixed audio samples
        """
        melody = self.render_track(composition["melody"])
        bass = self.render_track(composition["bass"])
        drums = self.render_drums(
            composition["drums"], 
            composition["duration_sec"]
        )
        
        # Pad to same length
        max_len = max(len(melody), len(bass), len(drums))
        
        def pad(arr):
            if len(arr) < max_len:
                return np.concatenate([arr, np.zeros(max_len - len(arr))])
            return arr[:max_len]
        
        # Mix tracks
        mixed = pad(melody) * 0.5 + pad(bass) * 0.4 + pad(drums) * 0.3
        
        # Normalize
        max_amp = np.max(np.abs(mixed))
        if max_amp > 0:
            mixed = mixed / max_amp * 0.8
        
        return mixed.astype(np.float32)
    
    def save_to_wav(self, audio: np.ndarray, file_path: str):
        """Save audio to WAV file."""
        audio_int16 = (audio * 32767).astype(np.int16)
        wavfile.write(file_path, SAMPLE_RATE, audio_int16)
    
    def render_and_save(self, composition: Dict, output_path: str) -> Dict:
        """Render and save composition."""
        audio = self.render_composition(composition)
        self.save_to_wav(audio, output_path)
        
        return {
            "output_file": output_path,
            "duration_sec": composition["duration_sec"],
            "sample_count": len(audio),
            "sample_rate": SAMPLE_RATE
        }