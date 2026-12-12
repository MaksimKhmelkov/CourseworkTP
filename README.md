# 🎵 Music Generator

A Python-based service for algorithmic music generation. This project generates random musical compositions in various genres, taking into account basic music theory, and exports the result to MP3. 

**Coursework for the discipline: "Programming Technologies"**

## ✨ Features
- **Genre Selection:** Generate music in different styles (Rock, Calm, Lo-Fi).
- **Algorithmic Composition:** Creates melodies using motifs, repetitions, and cadences.
- **Sound Synthesis:** Generates raw audio waves (sine waves, kick drums) with ADSR envelopes.
- **MP3 Export:** Encodes the final audio mix into a standard MP3 file.
- **Interactive CLI:** User-friendly console interface for selecting parameters.

## 🛠️ Tech Stack & Dependencies
- **Python 3.8+**
- **NumPy:** High-performance array computing for audio wave generation.
- **SciPy:** Handling and saving raw audio data to WAV format.
- **lameenc:** Pure Python MP3 encoding (no external FFmpeg required).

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
