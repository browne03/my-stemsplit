"""Reading and writing audio files. Audio is always shaped (channels, samples)."""
import numpy as np
import soundfile as sf
from .validation import ValidationError, validate_audio

def read_audio(path):
    try:
        info = sf.info(str(path))
        validate_audio(info.channels, info.frames, info.samplerate)
        audio, sample_rate = sf.read(str(path), dtype="float32", always_2d=True)
    except sf.LibsndfileError as error:
        raise ValidationError("damaged", "This file can't be read. It may be damaged.") from error
    if not np.isfinite(audio).all():
        raise ValidationError("damaged", "This file contains invalid samples.")
    return audio.T, sample_rate

def write_stem(path, audio, sample_rate):
    sf.write(str(path), audio.T, sample_rate, format="WAV", subtype="FLOAT")