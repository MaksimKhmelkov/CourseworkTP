"""
Graphical User Interface for Music Generator.
Tkinter-based, no genres - pure graph generation with parameters.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import json
import random
import time
from datetime import datetime
import threading

from generator.presets import DEFAULT_SETTINGS
from generator.melody import MelodyGenerator
from generator.renderer import AudioRenderer
from generator.encoder import Mp3Encoder
from generator.exceptions import MusicException


class MusicGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Music Generator")
        self.root.geometry("820x620")
        self.root.minsize(700, 500)

        self.history_file = "music_history.json"
        self.history = self.load_history()

        # Main frame
        self.main_frame = ttk.Frame(root, padding="15")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)

        # Title
        ttk.Label(
            self.main_frame,
            text="Music Generator (Graph-based)",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, pady=(0, 15))

        # Navigation
        nav = ttk.Frame(self.main_frame)
        nav.grid(row=1, column=0, sticky=(tk.W, tk.E))
        ttk.Button(nav, text="Generate", command=self.show_generate).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav, text="My Recordings", command=self.show_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav, text="Exit", command=root.quit).pack(side=tk.RIGHT, padx=5)

        # Content
        self.content = ttk.Frame(self.main_frame)
        self.content.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        self.main_frame.rowconfigure(2, weight=1)
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

        self.show_generate()

    # ---------- History persistence ----------
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_history(self):
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ---------- Generate screen ----------
    def show_generate(self):
        self.clear_content()

        form = ttk.LabelFrame(self.content, text="Generation Parameters", padding=15)
        form.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # BPM
        ttk.Label(form, text="Tempo (BPM):").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.bpm_var = tk.StringVar(value=str(DEFAULT_SETTINGS["bpm"]))
        ttk.Entry(form, textvariable=self.bpm_var, width=12).grid(row=0, column=1, sticky=tk.W, pady=4)

        # Scale
        ttk.Label(form, text="Scale:").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.scale_var = tk.StringVar(value=DEFAULT_SETTINGS["scale_type"])
        scale_combo = ttk.Combobox(
            form, textvariable=self.scale_var,
            values=["major", "minor"], state="readonly", width=10
        )
        scale_combo.grid(row=1, column=1, sticky=tk.W, pady=4)

        # Base frequency
        ttk.Label(form, text="Base freq (Hz):").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.freq_var = tk.StringVar(value=str(DEFAULT_SETTINGS["base_freq"]))
        ttk.Entry(form, textvariable=self.freq_var, width=12).grid(row=2, column=1, sticky=tk.W, pady=4)

        # Alpha
        ttk.Label(form, text="Alpha (smoothness):").grid(row=3, column=0, sticky=tk.W, pady=4)
        self.alpha_var = tk.StringVar(value=str(DEFAULT_SETTINGS["alpha"]))
        ttk.Entry(form, textvariable=self.alpha_var, width=12).grid(row=3, column=1, sticky=tk.W, pady=4)

        # Duration
        ttk.Label(form, text="Duration (sec):").grid(row=4, column=0, sticky=tk.W, pady=4)
        self.dur_var = tk.StringVar(value=str(DEFAULT_SETTINGS["duration_sec"]))
        ttk.Entry(form, textvariable=self.dur_var, width=12).grid(row=4, column=1, sticky=tk.W, pady=4)

        # Output filename
        ttk.Label(form, text="Output file:").grid(row=5, column=0, sticky=tk.W, pady=4)
        self.file_var = tk.StringVar(value="my_song.mp3")
        ttk.Entry(form, textvariable=self.file_var, width=30).grid(row=5, column=1, sticky=tk.W, pady=4)

        # Buttons
        btns = ttk.Frame(form)
        btns.grid(row=6, column=0, columnspan=2, pady=(15, 0), sticky=tk.W)
        self.gen_btn = ttk.Button(btns, text="Generate", command=self.start_generation)
        self.gen_btn.pack(side=tk.LEFT, padx=5)
        ttk.Button(btns, text="Defaults", command=self.reset_defaults).pack(side=tk.LEFT, padx=5)

        # Progress
        self.progress = ttk.Progressbar(form, mode="indeterminate", length=300)
        self.progress.grid(row=7, column=0, columnspan=2, pady=(10, 0), sticky=tk.W)

        # Status
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(form, textvariable=self.status_var).grid(
            row=8, column=0, columnspan=2, pady=(5, 0), sticky=tk.W
        )

        # Info
        self.info_var = tk.StringVar(value="")
        ttk.Label(form, textvariable=self.info_var, wraplength=500, foreground="gray").grid(
            row=9, column=0, columnspan=2, pady=(10, 0), sticky=tk.W
        )

    def reset_defaults(self):
        self.bpm_var.set(str(DEFAULT_SETTINGS["bpm"]))
        self.scale_var.set(DEFAULT_SETTINGS["scale_type"])
        self.freq_var.set(str(DEFAULT_SETTINGS["base_freq"]))
        self.alpha_var.set(str(DEFAULT_SETTINGS["alpha"]))
        self.dur_var.set(str(DEFAULT_SETTINGS["duration_sec"]))

    def start_generation(self):
        try:
            settings = {
                "bpm": int(self.bpm_var.get()),
                "base_freq": float(self.freq_var.get()),
                "scale_type": self.scale_var.get(),
                "duration_sec": float(self.dur_var.get()),
                "alpha": float(self.alpha_var.get()),
                "min_note": DEFAULT_SETTINGS["min_note"],
                "max_note": DEFAULT_SETTINGS["max_note"],
            }
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric input")
            return

        filename = self.file_var.get().strip()
        if not (filename.endswith(".mp3") or filename.endswith(".wav")):
            messagebox.showerror("Error", "Filename must end with .mp3 or .wav")
            return

        self.gen_btn.config(state=tk.DISABLED)
        self.progress.start()
        self.status_var.set("Generating...")

        t = threading.Thread(target=self.generate, args=(settings, filename), daemon=True)
        t.start()

    def generate(self, settings, filename):
        try:
            # ===== НОВАЯ ЛОГИКА: уникальное имя файла =====
            base, ext = os.path.splitext(filename)
            candidate = filename
            counter = 1
        
            # Если файл уже существует — добавляем _1, _2, _3...
            while os.path.exists(candidate):
                candidate = f"{base}_{counter}{ext}"
                counter += 1
        
            filename = candidate
            # ===== КОНЕЦ НОВОЙ ЛОГИКИ =====

            self.status_var.set("Building melody graph...")
            generator = MelodyGenerator(settings)
            composition = generator.generate()

            self.status_var.set("Rendering audio...")
            renderer = AudioRenderer()
            wav_filename = filename.replace(".mp3", ".wav")
            stats = renderer.render_and_save(composition, wav_filename)

            if filename.endswith(".mp3"):
                self.status_var.set("Encoding MP3...")
                encoder = Mp3Encoder(sample_rate=44100, channels=1, bitrate=192)
                encoder.encode_wav_to_mp3(wav_filename, filename)
                size = os.path.getsize(filename)
                os.remove(wav_filename)
                saved_name = filename
            else:
                size = os.path.getsize(wav_filename)
                saved_name = wav_filename

            entry = {
                "filename": saved_name,
                "bpm": settings["bpm"],
                "scale": settings["scale_type"],
                "alpha": settings["alpha"],
                "duration": stats["duration_sec"],
                "size_kb": round(size / 1024, 1),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "path": os.path.abspath(saved_name),
            }
            self.history.insert(0, entry)
            self.save_history()

            info = (f"Melody: {len(composition['melody'])} notes | "
                    f"Bass: {len(composition['bass'])} notes | "
                    f"Drums: {len(composition['drums'])} events")
            self.root.after(0, self.generation_done, saved_name, info)

        except MusicException as e:
            self.root.after(0, self.generation_failed, str(e))
        except Exception as e:
            self.root.after(0, self.generation_failed, f"Unexpected: {e}")

    def generation_done(self, filename, info):
        self.progress.stop()
        self.gen_btn.config(state=tk.NORMAL)
        self.status_var.set(f"Done: {filename}")
        self.info_var.set(info)
        messagebox.showinfo("Success", f"Saved: {filename}")

    def generation_failed(self, msg):
        self.progress.stop()
        self.gen_btn.config(state=tk.NORMAL)
        self.status_var.set(f"Error: {msg}")
        messagebox.showerror("Error", msg)

    # ---------- History screen ----------
    def show_history(self):
        self.clear_content()

        ttk.Label(self.content, text="My Recordings", font=("Arial", 14, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10)
        )

        if not self.history:
            ttk.Label(self.content, text="No recordings yet.").grid(row=1, column=0)
            return

        cols = ("file", "bpm", "scale", "alpha", "dur", "size", "date")
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=15)
        for c, title, w in zip(
            cols,
            ["File", "BPM", "Scale", "Alpha", "Dur(s)", "Size(KB)", "Created"],
            [180, 60, 70, 60, 70, 80, 140]
        ):
            tree.heading(c, text=title)
            tree.column(c, width=w)
        tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        scroll = ttk.Scrollbar(self.content, orient=tk.VERTICAL, command=tree.yview)
        scroll.grid(row=1, column=1, sticky=(tk.N, tk.S))
        tree.config(yscrollcommand=scroll.set)

        for e in self.history:
            tree.insert("", tk.END, values=(
                e["filename"], e["bpm"], e["scale"], e["alpha"],
                f"{e['duration']:.1f}", e["size_kb"], e["created_at"]
            ))

        btns = ttk.Frame(self.content)
        btns.grid(row=2, column=0, columnspan=2, pady=(10, 0), sticky=tk.W)
        ttk.Button(btns, text="Play", command=lambda: self.play(tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btns, text="Open Folder", command=lambda: self.open_folder(tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btns, text="Clear", command=self.clear_history).pack(side=tk.RIGHT, padx=5)

    def play(self, tree):
        sel = tree.selection()
        if not sel:
            return
        f = tree.item(sel[0])["values"][0]
        if os.path.exists(f):
            os.startfile(f)
        else:
            messagebox.showerror("Error", f"Not found: {f}")

    def open_folder(self, tree):
        sel = tree.selection()
        if not sel:
            return
        f = tree.item(sel[0])["values"][0]
        d = os.path.dirname(os.path.abspath(f))
        if os.path.exists(d):
            os.startfile(d)

    def clear_history(self):
        if messagebox.askyesno("Confirm", "Clear all history?"):
            self.history = []
            self.save_history()
            self.show_history()


def main():
    random.seed(time.time_ns() ^ os.getpid())
    root = tk.Tk()
    MusicGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()