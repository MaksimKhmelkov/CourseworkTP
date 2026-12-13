# 🎵 Music Generator

A Python-based service for algorithmic music generation with a Graphical User Interface. This project generates random musical compositions in various genres, taking into account music theory, and exports the result to MP3.

**Coursework for the discipline: "Programming Technologies"**

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green)
![NumPy](https://img.shields.io/badge/Audio-NumPy-orange)

## ✨ Features

- **Graphical User Interface (GUI):** Built with Tkinter, featuring track generation, genre info, and a history of recordings.
- **Genre Selection:** Generate music in different styles (Rock, Calm, Lo-Fi).
- **Algorithmic Composition:** Creates melodies using motifs, repetitions, chord progressions, and cadences.
- **Advanced Sound Synthesis:**
  - 🎸 **Electric Guitar** (Power chords, distortion, palm-muting) for Rock.
  - 🎹 **Rhodes Piano** (Tape saturation, wow & flutter) for Lo-Fi.
  - 🌌 **Ambient Pad** (Detuned oscillators, slow attack) for Calm.
- **MP3 Export:** Encodes the final audio mix into a standard MP3 file.
- **True Randomness:** Uses `SystemRandom` to ensure every generation is unique.

## 🛠️ Tech Stack & Dependencies

- **Python 3.8+**
- **NumPy:** High-performance array computing for audio wave generation.
- **SciPy:** Handling and saving raw audio data to WAV format.
- **lameenc:** Pure Python MP3 encoding.
- **Tkinter:** Built-in GUI framework.

## 📦 Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/MaksimKhmelkov/CourseworkTP.git
   cd CourseworkTP
   ```

2. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Usage

### Console Mode

Run the main script to start the interactive console:

```bash
python main.py
```

### GUI Mode

Launch the graphical interface:

```bash
python run_gui.py
# or
python main.py --gui
```

## 📚 Connection to Laboratory Works

This coursework integrates the core concepts studied during the semester, adapted for Python:

- **Lab 1 (Containers):** Extensive use of Python's built-in list and dict structures, as well as numpy.ndarray for storing and manipulating audio samples and genre presets.
- **Lab 2 (Regular Expressions):** The re module is used in the CLI (main.py) to validate user input (e.g., checking genre names, validating custom filenames).
- **Lab 3 (Libraries/Modules):** The project is strictly divided into a reusable core package (generator/) and an application layer (main.py, gui.py), demonstrating modular architecture.
- **Lab 5 (Exceptions):** A custom exception hierarchy (MusicException and its subclasses) is implemented to handle invalid genres, audio generation errors, and file I/O issues gracefully.

## 👨‍💻 Author

Maksim Khmelkov
24VVI1