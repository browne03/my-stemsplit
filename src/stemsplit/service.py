import time
from dataclasses import dataclass
from pathlib import Path

from . import STEM_NAMES
from .ai import separate, warnings_for
from .audio_io import read_audio, write_stem
from .validation import validate_file

@dataclass
class JobResult:
    files: dict
    seconds: float
    took: float
    warnings: list

def save_stems(folder, stems, sample_rate):
    files = {name: folder / f"{name}.wav" for name in STEM_NAMES}
    for name, path in files.items():
        write_stem(path, stems[name], sample_rate)
    return files

def process_file(path, folder):
    started = time.perf_counter()
    folder = Path(folder)
    validate_file(path)
    audio, sample_rate = read_audio(path)
    folder.mkdir(parents=True, exist_ok=True)
    files = save_stems(folder, separate(audio, sample_rate), sample_rate)
    return JobResult(
        files=files,
        seconds=audio.shape[1] / sample_rate,
        took=time.perf_counter() - started,
        warnings=warnings_for(audio),
    )
