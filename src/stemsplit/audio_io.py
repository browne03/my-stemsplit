"""Reading and writing audio files"""
import soundfile as sf

def read_audio(path):
    """Return the audio in a file and its sample rate."""
    audio, sample_rate = sf.read(str(path), dtype="float32", always_2d=True)
    return audio.T, sample_rate

def write_stem(path, audio, sample_rate):
    """Save one stem as a WAV file"""
    sf.write(str(path), audio.T, sample_rate, format="WAV", subtype="FLOAT")