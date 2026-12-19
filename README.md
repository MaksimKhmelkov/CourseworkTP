# 🎵 Music Generator

A Python-based service for algorithmic music generation using a weighted graph approach. The program generates random musical compositions based on diatonic scale graphs and exports the result to MP3.

**Coursework for the discipline: "Programming Technologies"**

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green)
![NumPy](https://img.shields.io/badge/Audio-NumPy-orange)

## ✨ Features

- **Graph-based melody generation:** Notes are selected by traversing a weighted graph of diatonic scale degrees, where edge weights depend on the distance between notes (`w = 1/d^α`).
- **Smoothness control:** The `alpha` parameter controls how "smooth" or "jumpy" the melody is.
- **Multi-layer composition:** Each track consists of 5 independent layers:
  - 🎹 Lead (piano-like main melody)
  - 🎸 Guitar (appears every 3rd bar for variety)
  - 🎻 Strings (long background notes for atmosphere)
  - 🔔 Bells (accents at phrase endings)
  - 🎸 Bass + 🥁 Drums (rhythm foundation)
- **Graphical User Interface (GUI):** Built with Tkinter, featuring parameter tuning and a history of recordings.
- **Console interface:** Interactive parameter input via command line.
- **MP3 export:** Encodes the final audio mix into a standard MP3 file.
- **True randomness:** Uses `SystemRandom` to ensure every generation is unique.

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
   cd CourseworkTP/CourseworkTP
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

The program will show default parameters and ask if you want to change them:
- **BPM** — tempo (beats per minute)
- **Scale** — `major` (bright) or `minor` (melancholic)
- **Base freq** — root note frequency in Hz
- **Alpha** — smoothness parameter (higher = smoother melody)
- **Duration** — track length in seconds

### GUI Mode

Launch the graphical interface:

```bash
python run_gui.py
```

## 📚 Connection to Laboratory Works

This coursework integrates the core concepts studied during the semester:

- **Lab 1 (Containers):** Extensive use of Python's built-in `list` and `dict` structures, as well as `numpy.ndarray` for storing and manipulating audio samples and graph nodes.
- **Lab 2 (Regular Expressions):** The `re` module is used in the CLI (`main.py`) to validate user input (e.g., validating custom filenames).
- **Lab 3 (Libraries/Modules):** The project is strictly divided into a reusable core package (`generator/`) and an application layer (`main.py`, `gui.py`), demonstrating modular architecture.
- **Lab 5 (Exceptions):** A custom exception hierarchy (`MusicException` and its subclasses) is implemented to handle audio generation errors and file I/O issues gracefully.


## 👨‍💻 Author

**Maksim Khmelkov**
24VVI1
