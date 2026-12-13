# 🎵 Music Generator

A Python-based service for algorithmic music generation. This project generates random musical compositions in various genres, taking into account basic music theory, and exports the result to MP3.

**Coursework for the discipline: "Programming Technologies"**

## ✨ Features
- **Genre Selection:** Generate music in different styles (Rock, Calm, Lo-Fi)
- **Algorithmic Composition:** Creates melodies using motifs, repetitions, and cadences
- **Sound Synthesis:** Generates raw audio waves (sine waves, kick drums) with ADSR envelopes
- **MP3 Export:** Encodes the final audio mix into a standard MP3 file
- **Interactive CLI:** User-friendly console interface for selecting parameters

## 🛠️ Tech Stack & Dependencies
- **Python 3.8+**
- **NumPy:** High-performance array computing for audio wave generation
- **SciPy:** Handling and saving raw audio data to WAV format
- **lameenc:** Pure Python MP3 encoding (no external FFmpeg required)

## 📦 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/MaksimKhmelkov/CourseworkTP.git
   cd CourseworkTP

2. Install the required dependencies:
   ```bash
      pip install -r requirements.txt

🚀 Usage
Run the main script to start the interactive console:
   ```bash
   python main.py

Follow the on-screen prompts to select a genre and generate your track. The resulting MP3 file will be saved in the project directory.

🧪 Testing
Run all tests to verify the complete pipeline:
   ```bash
   python run_all_tests.py

12345678910111213
📚 Connection to Laboratory Works
This coursework integrates the core concepts studied during the semester, adapted for Python:
Lab 1 (Containers): Extensive use of Python's built-in list and dict structures, as well as numpy.ndarray for storing and manipulating audio samples and genre presets.
Lab 2 (Regular Expressions): The re module is used in the CLI (main.py) to validate user input (e.g., checking genre names, validating custom BPM inputs).
Lab 3 (Libraries): The project is strictly divided into a reusable core package (generator/) and an application layer (main.py), demonstrating modular architecture.
Lab 5 (Exceptions): A custom exception hierarchy (MusicException and its subclasses) is implemented to handle invalid genres, audio generation errors, and file I/O issues gracefully.

👨‍💻 Author
Maksim Khmelkov
24VVI1