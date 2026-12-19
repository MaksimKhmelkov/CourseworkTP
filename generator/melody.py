"""
Melody generation using weighted graph approach.
"""

import random
import math
from typing import List, Dict, Tuple
from generator.presets import InstrumentType, get_scale_intervals, midi_to_freq


class Note:
    """Represents a single musical note."""
    
    def __init__(self, midi_note: int, duration: float, 
                 instrument: InstrumentType, velocity: float = 0.8):
        self.midi_note = midi_note
        self.frequency = midi_to_freq(midi_note)
        self.duration = duration
        self.instrument = instrument
        self.velocity = velocity
    
    def __repr__(self):
        return (f"Note(midi={self.midi_note}, freq={self.frequency:.2f}Hz, "
                f"dur={self.duration:.2f}s, inst={self.instrument.value}, "
                f"vel={self.velocity:.2f})")


class MelodyGraph:
    """
    Weighted graph for melody generation.
    Nodes = MIDI notes, Edges = possible transitions with weights.
    """
    
    def __init__(self, base_midi: int, scale_type: str, 
                 min_note: int, max_note: int, alpha: float):
        """
        Build melody graph.
        
        Args:
            base_midi: Root note in MIDI notation
            scale_type: "major" or "minor"
            min_note: Minimum MIDI note
            max_note: Maximum MIDI note
            alpha: Weight parameter (higher = prefer closer notes)
        """
        self.nodes = []
        self.edges = {}  # node_index -> [(target_index, weight)]
        
        scale_intervals = get_scale_intervals(scale_type)
        
        # Create nodes for valid notes in range
        for midi in range(min_note, max_note + 1):
            interval = (midi - base_midi) % 12
            if interval in scale_intervals:
                self.nodes.append(midi)
        
        # Create edges with weights based on distance
        for i, note1 in enumerate(self.nodes):
            self.edges[i] = []
            for j, note2 in enumerate(self.nodes):
                if i != j:
                    distance = abs(note2 - note1)
                    # Weight = 1 / distance^alpha
                    # Higher alpha = stronger preference for close notes
                    weight = 1.0 / (distance ** alpha)
                    self.edges[i].append((j, weight))
    
    def pick_next(self, current_index: int) -> int:
        """
        Pick next node based on edge weights.
        
        Args:
            current_index: Current node index
            
        Returns:
            Index of next node
        """
        edges = self.edges[current_index]
        if not edges:
            return current_index
        
        # Extract weights
        weights = [w for _, w in edges]
        total_weight = sum(weights)
        
        # Normalize weights to probabilities
        probabilities = [w / total_weight for w in weights]
        
        # Random choice based on probabilities
        r = random.random()
        cumulative = 0.0
        for i, prob in enumerate(probabilities):
            cumulative += prob
            if r <= cumulative:
                return edges[i][0]
        
        return edges[-1][0]


class MelodyGenerator:
    """
    Generates melody using weighted graph approach.
    """
    
    def __init__(self, settings: Dict):
        """
        Initialize generator with settings.
        
        Args:
            settings: Dictionary with generation parameters
        """
        self.bpm = settings["bpm"]
        self.base_freq = settings["base_freq"]
        self.scale_type = settings["scale_type"]
        self.duration_sec = settings["duration_sec"]
        self.alpha = settings["alpha"]
        self.min_note = settings["min_note"]
        self.max_note = settings["max_note"]
        
        self.base_midi = round(69 + 12 * math.log2(self.base_freq / 440.0))
        
        # Build melody graph
        self.graph = MelodyGraph(
            self.base_midi, 
            self.scale_type,
            self.min_note, 
            self.max_note, 
            self.alpha
        )
        
        # Beat duration in seconds
        self.beat_duration = 60.0 / self.bpm
    
    def generate_rhythm(self, total_beats: int) -> List[float]:
        """
        Generate random rhythm pattern.
        
        Returns:
            List of note durations in beats
        """
        rhythm = []
        remaining = total_beats
        
        while remaining > 0:
            # Random duration: 0.25, 0.5, 1.0, or 2.0 beats
            choices = [0.25, 0.5, 1.0, 2.0]
            weights = [0.3, 0.4, 0.25, 0.05]  # Probabilities
            
            # Choose duration
            r = random.random()
            cumulative = 0.0
            duration = 0.5  # Default
            for i, prob in enumerate(weights):
                cumulative += prob
                if r <= cumulative:
                    duration = choices[i]
                    break
            
            # Don't exceed remaining beats
            duration = min(duration, remaining)
            
            # 15% chance of rest (silence)
            if random.random() < 0.15:
                rhythm.append(0.0)  # Rest
            else:
                rhythm.append(duration)
            
            remaining -= duration
        
        return rhythm
    
    def generate_melody_line(self, total_beats: int, 
                             instrument: InstrumentType) -> List[Note]:
        """
        Generate melody line using graph.
        
        Args:
            total_beats: Total number of beats
            instrument: Instrument type
            
        Returns:
            List of Note objects
        """
        # Generate rhythm
        rhythm = self.generate_rhythm(total_beats)
        
        # Start from base note
        current_index = 0
        for i, midi in enumerate(self.graph.nodes):
            if midi == self.base_midi:
                current_index = i
                break
        
        notes = []
        for duration in rhythm:
            if duration == 0.0:
                # Rest
                notes.append(Note(0, duration, InstrumentType.REST, 0.0))
            else:
                # Get current MIDI note
                midi_note = self.graph.nodes[current_index]
                
                # Random velocity (loudness)
                velocity = random.uniform(0.5, 0.9)
                
                # Create note
                note = Note(midi_note, duration, instrument, velocity)
                notes.append(note)
                
                # Move to next note in graph
                current_index = self.graph.pick_next(current_index)
        
        return notes
    
    def generate_bass_line(self, total_beats: int) -> List[Note]:
        """
        Generate bass line (simpler, longer notes).
        
        Args:
            total_beats: Total number of beats
            
        Returns:
            List of Note objects
        """
        notes = []
        remaining = total_beats
        
        current_index = 0
        for i, midi in enumerate(self.graph.nodes):
            if midi == self.base_midi:
                current_index = i
                break
        
        while remaining > 0:
            # Bass plays longer notes: 1.0 or 2.0 beats
            duration = random.choice([1.0, 2.0])
            duration = min(duration, remaining)
            
            # Bass plays lower notes (one octave down)
            midi_note = self.graph.nodes[current_index] - 12
            midi_note = max(self.min_note, midi_note)  # Don't go below min
            
            velocity = random.uniform(0.6, 0.8)
            note = Note(midi_note, duration, InstrumentType.BASS, velocity)
            notes.append(note)
            
            # Move in graph
            current_index = self.graph.pick_next(current_index)
            
            remaining -= duration
        
        return notes
    
    def generate_drums(self, total_beats: int) -> List[Tuple[float, InstrumentType]]:
        """
        Generate drum pattern.
        
        Returns:
            List of (time_in_seconds, instrument) tuples
        """
        events = []
        beat_time = self.beat_duration
        
        for beat in range(total_beats):
            time = beat * beat_time
            
            # Kick on beats 0, 4, 8, 12... (every 4 beats)
            if beat % 4 == 0 and random.random() < 0.8:
                events.append((time, InstrumentType.KICK))
            
            # Snare on beats 2, 6, 10, 14... (every 4 beats, offset by 2)
            if beat % 4 == 2 and random.random() < 0.7:
                events.append((time, InstrumentType.SNARE))
            
            # Hi-hat on every beat with some randomness
            if random.random() < 0.6:
                events.append((time, InstrumentType.HIHAT))
            
            # Extra hi-hat on off-beats (0.5, 1.5, 2.5...)
            if random.random() < 0.3:
                events.append((time + beat_time * 0.5, InstrumentType.HIHAT))
        
        return events
    
    def generate(self) -> Dict[str, List]:
        """
        Generate complete composition with multiple layers.
        """
        total_beats = int(self.duration_sec / self.beat_duration)
    
        # Main melody - piano
        melody = self.generate_melody_line(total_beats, InstrumentType.LEAD)
    
        # Guitar - plays every 3rd bar (alternating with piano)
        guitar = self.generate_guitar_layer(total_beats)
    
        # Strings - long background notes (every 4 beats)
        strings = self.generate_strings_layer(total_beats)
    
        # Bass
        bass = self.generate_bass_line(total_beats)
    
        # Drums
        drums = self.generate_drums(total_beats)
    
        # Bell accents - short chimes at phrase endings
        bells = self.generate_bell_accents(total_beats)
    
        return {
            "melody": melody,
            "guitar": guitar,
            "strings": strings,
            "bass": bass,
            "drums": drums,
            "bells": bells,
            "total_beats": total_beats,
            "duration_sec": self.duration_sec
        }
    def generate_guitar_layer(self, total_beats: int) -> List[Note]:
        """
        Guitar plays during bars 3, 6, 9... (every 3rd bar).
        This creates alternating texture with piano.
        """
        notes = []
        beats_per_bar = 4
        total_bars = total_beats // beats_per_bar
    
        current_index = self._find_start_index()
    
        for bar in range(total_bars):
            # Guitar plays every 3rd bar (bars 2, 5, 8...)
            if (bar + 1) % 3 != 0:
                # Skip this bar - add silence to keep timing
                for _ in range(beats_per_bar):
                    notes.append(Note(0, 1.0, InstrumentType.REST, 0.0))
                continue
        
            # Play 4 eighth notes in this bar
            for _ in range(beats_per_bar * 2):
                midi_note = self.graph.nodes[current_index]
                velocity = random.uniform(0.5, 0.8)
                note = Note(midi_note, 0.5, InstrumentType.GUITAR, velocity)
                notes.append(note)
                current_index = self.graph.pick_next(current_index)
    
        return notes

    def generate_strings_layer(self, total_beats: int) -> List[Note]:
        """
        Strings play long notes in the background (one note per bar).
        Creates atmosphere without being intrusive.
        """
        notes = []
        beats_per_bar = 4
        total_bars = total_beats // beats_per_bar
    
        current_index = self._find_start_index()
    
        for bar in range(total_bars):
            midi_note = self.graph.nodes[current_index] - 12  # One octave lower
            midi_note = max(self.min_note, midi_note)
            # Long note - whole bar
            note = Note(midi_note, float(beats_per_bar), InstrumentType.STRINGS, 0.5)
            notes.append(note)
            # Move in graph every 2 bars (slow changes)
            if bar % 2 == 1:
                current_index = self.graph.pick_next(current_index)
    
        return notes

    def generate_bell_accents(self, total_beats: int) -> List[Note]:
        """
        Bells ring at the end of every 4th bar as accents.
        """
        notes = []
        beats_per_bar = 4
        total_bars = total_beats // beats_per_bar
    
        current_index = self._find_start_index()
    
        for bar in range(total_bars):
            if (bar + 1) % 4 == 0:
                # Bell rings at end of this bar
                midi_note = self.graph.nodes[current_index] + 12  # One octave up
                midi_note = min(self.max_note, midi_note)
                note = Note(midi_note, 1.5, InstrumentType.BELL, 0.6)
                notes.append(note)
            else:
                # Silence during this bar
                notes.append(Note(0, float(beats_per_bar), InstrumentType.REST, 0.0))
        
            current_index = self.graph.pick_next(current_index)
    
        return notes

    def _find_start_index(self) -> int:
        """Helper to find the index of base_midi in graph nodes."""
        for i, midi in enumerate(self.graph.nodes):
            if midi == self.base_midi:
                return i
        return 0