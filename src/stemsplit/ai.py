import logging
import os
import tempfile
from math import gcd
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from . import STEM_NAMES
from .audio_io import read_audio, write_stem
from .validation import ValidationError

MODEL = "htdemucs_ft.yaml"
MODEL_FOLDER = Path.home() / ".stemsplit" / "models"

MODEL_RATE = 44_100

SAFE_PEAK = 0.5

def load_model(folder):
    os.environ.setdefault("TQDM_DISABLE", "1") 
    try:
        from audio_separator.separator import Separator
    except ImportError as error:
        raise ValidationError("no_model", "The AI model isn't installed. " "Run: python -m pip install -r requirements-app.txt") from error
    model = Separator(output_dir=str(folder), output_format="WAV", use_soundfile=True, normalization_threshold=1.0, model_file_dir=str(MODEL_FOLDER), log_level=logging.ERROR)
    model.load_model(MODEL)
    return model

def run_model(song):
    with tempfile.TemporaryDirectory(prefix="my-stemsplit-") as folder:
        folder = Path(folder)
        write_stem(folder / "song.wav", song, MODEL_RATE)
        load_model(folder).separate(str(folder / "song.wav"), {name: name for name in STEM_NAMES})
        return {name: read_audio(folder / f"{name}.wav")[0] for name in STEM_NAMES}
    
def change_rate(audio, old, new):
    if old == new:
        return audio
    shared = gcd(old, new)
    return resample_poly(audio, new // shared, old // shared, axis=1).astype(np.float32)

def separate(audio, sample_rate):
    channels, length = audio.shape
    if not audio.any():
        return {name: np.zeros_like(audio) for name in STEM_NAMES}
    volume = SAFE_PEAK / np.abs(audio).max()
    stereo = np.broadcast_to(audio * volume, (2, length))
    stems = {}
    for name, stem in run_model(change_rate(stereo, sample_rate, MODEL_RATE)).items():
        stem = change_rate(stem, MODEL_RATE, sample_rate)[:, :length] / volume
        stems[name] = stem if channels == 2 else stem.mean(axis=0, keepdims=True)
    left_over = audio - sum(stems.values())
    return {name: (stem + left_over / len(stems)).astype(np.float32) for name, stem in stems.items()}

def warnings_for(audio):
    return [] if audio.any() else ["The song is silent, so every stem is silent."]