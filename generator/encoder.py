"""
MP3 Encoder: converts raw WAV files to MP3 format using lameenc.
"""

import os
import lameenc
from generator.exceptions import Mp3EncodingException


class Mp3Encoder:
    """
    Encodes PCM audio data (from WAV files) into MP3 format.
    """
    
    def __init__(self, sample_rate: int = 44100, channels: int = 1, bitrate: int = 192):
        """
        Initialize MP3 encoder settings.
        
        Args:
            sample_rate: Audio sample rate in Hz (default: 44100).
            channels: Number of audio channels (1 = mono, 2 = stereo).
            bitrate: MP3 bitrate in kbps (default: 192).
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.bitrate = bitrate
        
    def encode_wav_to_mp3(self, wav_path: str, mp3_path: str) -> None:
        """
        Read a WAV file and encode it to MP3.
        
        Args:
            wav_path: Path to the input WAV file.
            mp3_path: Path to the output MP3 file.
            
        Raises:
            Mp3EncodingException: If encoding fails or file is not found.
        """
        if not os.path.exists(wav_path):
            raise Mp3EncodingException(f"WAV file not found: {wav_path}", "file_read")
            
        try:
            # Read WAV file and skip the 44-byte header to get raw PCM data
            with open(wav_path, 'rb') as f:
                f.seek(44)
                pcm_data = f.read()
                
            # Initialize lameenc encoder
            encoder = lameenc.Encoder()
            encoder.set_bit_rate(self.bitrate)
            encoder.set_in_sample_rate(self.sample_rate)
            encoder.set_channels(self.channels)
            encoder.set_quality(2)  # 2 = high quality, 7 = fast
            
            # Encode PCM data to MP3
            mp3_data = encoder.encode(pcm_data)
            mp3_data += encoder.flush()
            
            # Write MP3 data to file
            with open(mp3_path, 'wb') as f:
                f.write(mp3_data)
                
        except lameenc.Error as e:
            raise Mp3EncodingException(str(e), "lameenc_encoding")
        except Exception as e:
            raise Mp3EncodingException(str(e), "file_io")