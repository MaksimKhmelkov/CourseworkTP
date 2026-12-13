"""
Audio renderer: mixes multiple instrument tracks and exports to WAV format.
"""

import numpy as np
from scipy.io import wavfile
from typing import List, Dict
from generator.melody import Note, MelodyGenerator
from generator.instruments import SineInstrument, KickInstrument, SAMPLE_RATE
from generator.presets import InstrumentType
from generator.exceptions import FileWriteException, AudioGenerationException


class AudioRenderer:
    """
    Renders a melody (list of notes) into a single audio waveform
    and exports it to WAV format.
    """
    
    def __init__(self):
        """Initialize instrument instances."""
        self.instruments = {
            InstrumentType.SINE: SineInstrument(),
            InstrumentType.KICK: KickInstrument()
        }
    
    def render_note(self, note: Note) -> np.ndarray:
        """
        Render a single note into audio samples.
        
        Args:
            note: Note object with frequency, duration, and instrument type.
            
        Returns:
            NumPy array of float32 samples.
        """
        if note.instrument not in self.instruments:
            raise AudioGenerationException(
                f"Unknown instrument type: {note.instrument}",
                "instrument",
                note.instrument
            )
        
        instrument = self.instruments[note.instrument]
        return instrument.generate(note.duration_sec, note.frequency)
    
    def render_melody(self, melody: List[Note]) -> np.ndarray:
        """
        Render a complete melody into a single audio waveform.
        Notes are played sequentially (not mixed).
        
        Args:
            melody: List of Note objects.
            
        Returns:
            NumPy array of float32 samples representing the full melody.
        """
        if not melody:
            raise AudioGenerationException("Melody is empty", "melody", melody)
        
        # Render each note
        rendered_notes = []
        for note in melody:
            samples = self.render_note(note)
            rendered_notes.append(samples)
        
        # Concatenate all notes sequentially
        full_audio = np.concatenate(rendered_notes)
        
        # Normalize to prevent clipping (scale to [-1.0, 1.0])
        max_amplitude = np.max(np.abs(full_audio))
        if max_amplitude > 0:
            full_audio = full_audio / max_amplitude * 0.95  # Leave some headroom
        
        return full_audio
    
    def save_to_wav(self, audio: np.ndarray, file_path: str) -> None:
        """
        Save audio samples to a WAV file.
        
        Args:
            audio: NumPy array of float32 samples.
            file_path: Output file path (e.g., "output.wav").
            
        Raises:
            FileWriteException: If file cannot be written.
        """
        try:
            # Convert float32 [-1.0, 1.0] to int16 [-32768, 32767]
            audio_int16 = (audio * 32767).astype(np.int16)
            
            # Write to WAV file
            wavfile.write(file_path, SAMPLE_RATE, audio_int16)
            
        except Exception as e:
            raise FileWriteException(file_path, str(e))
    
    def render_and_save(self, melody: List[Note], output_path: str) -> Dict:
        """
        Render melody and save to WAV file.
        
        Args:
            melody: List of Note objects.
            output_path: Output WAV file path.
            
        Returns:
            Dictionary with rendering statistics.
        """
        # Render melody
        audio = self.render_melody(melody)
        
        # Save to WAV
        self.save_to_wav(audio, output_path)
        
        # Calculate statistics
        duration_sec = len(audio) / SAMPLE_RATE
        
        return {
            "output_file": output_path,
            "duration_sec": duration_sec,
            "sample_count": len(audio),
            "sample_rate": SAMPLE_RATE
        }