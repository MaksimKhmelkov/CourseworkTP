"""
Graphical User Interface for Music Generator.
Built with Tkinter (built-in Python GUI library).
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import json
from datetime import datetime
import threading

from generator.presets import get_genre, get_available_genres, display_genres
from generator.melody import MelodyGenerator
from generator.renderer import AudioRenderer
from generator.encoder import Mp3Encoder
from generator.exceptions import MusicException


class MusicGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Music Generator")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # History file to store generated tracks
        self.history_file = "music_history.json"
        self.history = self.load_history()
        
        # Create main container
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(
            self.main_frame, 
            text="🎵 Music Generator", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Navigation buttons
        nav_frame = ttk.Frame(self.main_frame)
        nav_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(nav_frame, text="Generate Music", command=self.show_generate).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav_frame, text="View Genres", command=self.show_genres).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav_frame, text="My Recordings", command=self.show_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav_frame, text="Exit", command=root.quit).pack(side=tk.RIGHT, padx=5)
        
        # Content area
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        self.main_frame.rowconfigure(2, weight=1)
        self.content_frame.columnconfigure(0, weight=1)
        self.content_frame.rowconfigure(0, weight=1)
        
        # Show initial screen
        self.show_generate()
    
    def load_history(self):
        """Load history from JSON file."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_history(self):
        """Save history to JSON file."""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)
    
    def clear_content(self):
        """Clear content area."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_generate(self):
        """Show music generation interface."""
        self.clear_content()
        
        # Genre selection
        ttk.Label(self.content_frame, text="Select Genre:", font=("Arial", 12, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        
        self.genre_var = tk.StringVar()
        genres = get_available_genres()
        genre_combo = ttk.Combobox(
            self.content_frame, 
            textvariable=self.genre_var, 
            values=genres, 
            state="readonly",
            width=30
        )
        genre_combo.grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        genre_combo.set(genres[0] if genres else "")
        
        # Filename input
        ttk.Label(self.content_frame, text="Output Filename:", font=("Arial", 12, "bold")).grid(
            row=2, column=0, sticky=tk.W, pady=(0, 5)
        )
        
        self.filename_var = tk.StringVar(value="my_song.mp3")
        filename_entry = ttk.Entry(self.content_frame, textvariable=self.filename_var, width=40)
        filename_entry.grid(row=3, column=0, sticky=tk.W, pady=(0, 10))
        
        # Generate button
        self.generate_btn = ttk.Button(
            self.content_frame, 
            text="Generate Music", 
            command=self.start_generation
        )
        self.generate_btn.grid(row=4, column=0, sticky=tk.W, pady=(0, 10))
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self.content_frame, 
            mode='indeterminate',
            length=300
        )
        self.progress.grid(row=5, column=0, sticky=tk.W, pady=(0, 10))
        
        # Status label
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = ttk.Label(self.content_frame, textvariable=self.status_var)
        self.status_label.grid(row=6, column=0, sticky=tk.W)
        
        # Genre info
        self.genre_info = ttk.Label(self.content_frame, text="", wraplength=600)
        self.genre_info.grid(row=7, column=0, sticky=tk.W, pady=(10, 0))
        
        # Update genre info when selection changes
        genre_combo.bind('<<ComboboxSelected>>', self.update_genre_info)
        self.update_genre_info()
    
    def update_genre_info(self, event=None):
        """Update genre information display."""
        genre_name = self.genre_var.get()
        if genre_name:
            try:
                genre = get_genre(genre_name)
                drums = ", ".join([d.value for d in genre["drums"]]) if genre["drums"] else "none"
                info = (f"Name: {genre['name']} | BPM: {genre['bpm']} | "
                       f"Lead: {genre['lead'].value} | Bass: {genre['bass'].value} | "
                       f"Drums: {drums}\n{genre['description']}")
                self.genre_info.config(text=info)
            except:
                self.genre_info.config(text="")
    
    def start_generation(self):
        """Start music generation in a separate thread."""
        genre_name = self.genre_var.get()
        filename = self.filename_var.get().strip()
        
        if not genre_name:
            messagebox.showerror("Error", "Please select a genre")
            return
        
        if not filename.endswith('.mp3') and not filename.endswith('.wav'):
            messagebox.showerror("Error", "Filename must end with .mp3 or .wav")
            return
        
        # Disable button during generation
        self.generate_btn.config(state=tk.DISABLED)
        self.progress.start()
        self.status_var.set("Generating...")
        
        # Run generation in background thread
        thread = threading.Thread(target=self.generate_music, args=(genre_name, filename))
        thread.daemon = True
        thread.start()
    
    def generate_music(self, genre_name, filename):
        """Generate music (runs in background thread)."""
        try:
            self.status_var.set("Loading genre settings...")
            genre = get_genre(genre_name)
            
            self.status_var.set("Generating melody...")
            melody_generator = MelodyGenerator(genre)
            tracks = melody_generator.generate_melody(target_duration_sec=20.0)
            
            self.status_var.set("Rendering audio...")
            renderer = AudioRenderer()
            wav_filename = filename.replace('.mp3', '.wav')
            stats = renderer.render_and_save(tracks, wav_filename)
            
            if filename.endswith('.mp3'):
                self.status_var.set("Encoding to MP3...")
                encoder = Mp3Encoder(sample_rate=44100, channels=1, bitrate=192)
                encoder.encode_wav_to_mp3(wav_filename, filename)
                os.remove(wav_filename)
                file_size = os.path.getsize(filename)
            else:
                file_size = os.path.getsize(wav_filename)
                filename = wav_filename
            
            # Add to history
            history_entry = {
                "filename": filename,
                "genre": genre_name,
                "duration": stats['duration_sec'],
                "size_kb": round(file_size / 1024, 1),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "path": os.path.abspath(filename)
            }
            self.history.insert(0, history_entry)
            self.save_history()
            
            # Update UI from main thread
            self.root.after(0, self.generation_complete, filename)
            
        except MusicException as e:
            self.root.after(0, self.generation_error, str(e))
        except Exception as e:
            self.root.after(0, self.generation_error, f"Unexpected error: {e}")
    
    def generation_complete(self, filename):
        """Handle successful generation."""
        self.progress.stop()
        self.generate_btn.config(state=tk.NORMAL)
        self.status_var.set(f"✓ Done! Saved: {filename}")
        messagebox.showinfo("Success", f"Music generated successfully!\nSaved: {filename}")
    
    def generation_error(self, error_msg):
        """Handle generation error."""
        self.progress.stop()
        self.generate_btn.config(state=tk.NORMAL)
        self.status_var.set(f"✗ Error: {error_msg}")
        messagebox.showerror("Error", error_msg)
    
    def show_genres(self):
        """Show available genres."""
        self.clear_content()
        
        ttk.Label(self.content_frame, text="Available Genres", font=("Arial", 14, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10)
        )
        
        # Display genres in a text widget
        text_widget = tk.Text(self.content_frame, wrap=tk.WORD, height=15, width=70)
        text_widget.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        genres_info = display_genres()
        text_widget.insert(tk.END, genres_info)
        text_widget.config(state=tk.DISABLED)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.content_frame, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        text_widget.config(yscrollcommand=scrollbar.set)
    
    def show_history(self):
        """Show generated recordings history."""
        self.clear_content()
        
        ttk.Label(self.content_frame, text="My Recordings", font=("Arial", 14, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10)
        )
        
        if not self.history:
            ttk.Label(self.content_frame, text="No recordings yet. Generate some music!").grid(
                row=1, column=0, sticky=tk.W
            )
            return
        
        # Create treeview for history
        columns = ("filename", "genre", "duration", "size", "created")
        tree = ttk.Treeview(self.content_frame, columns=columns, show="headings", height=15)
        
        # Define headings
        tree.heading("filename", text="Filename")
        tree.heading("genre", text="Genre")
        tree.heading("duration", text="Duration (s)")
        tree.heading("size", text="Size (KB)")
        tree.heading("created", text="Created")
        
        # Define column widths
        tree.column("filename", width=200)
        tree.column("genre", width=100)
        tree.column("duration", width=100)
        tree.column("size", width=100)
        tree.column("created", width=150)
        
        tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.content_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        tree.config(yscrollcommand=scrollbar.set)
        
        # Insert history items
        for entry in self.history:
            tree.insert("", tk.END, values=(
                entry["filename"],
                entry["genre"],
                f"{entry['duration']:.1f}",
                entry["size_kb"],
                entry["created_at"]
            ))
        
        # Action buttons
        btn_frame = ttk.Frame(self.content_frame)
        btn_frame.grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        
        ttk.Button(btn_frame, text="Play Selected", command=lambda: self.play_selected(tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Open Folder", command=lambda: self.open_folder(tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear History", command=self.clear_history).pack(side=tk.RIGHT, padx=5)
    
    def play_selected(self, tree):
        """Play selected recording."""
        selection = tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Please select a recording")
            return
        
        item = tree.item(selection[0])
        filename = item["values"][0]
        
        if os.path.exists(filename):
            try:
                os.startfile(filename)  # Windows
            except:
                messagebox.showinfo("Info", f"File: {filename}")
        else:
            messagebox.showerror("Error", f"File not found: {filename}")
    
    def open_folder(self, tree):
        """Open folder containing selected file."""
        selection = tree.selection()
        if not selection:
            return
        
        item = tree.item(selection[0])
        filepath = item["values"][0]
        folder = os.path.dirname(filepath)
        
        if os.path.exists(folder):
            os.startfile(folder)  # Windows
        else:
            messagebox.showerror("Error", f"Folder not found: {folder}")
    
    def clear_history(self):
        """Clear history."""
        if messagebox.askyesno("Confirm", "Clear all history?"):
            self.history = []
            self.save_history()
            self.show_history()


def main():
    """Launch GUI application."""
    root = tk.Tk()
    app = MusicGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()