import os
import time
from dataclasses import dataclass
from pathlib import Path

from . import STEM_NAMES
from .ai import separate, warnings_for
from .audio_io import read_audio, write_stem
from .validation import ValidationError, validate_file

@dataclass
class JobResult:
    files: dict
    seconds: float
    took: float
    warnings: list

def save_stems(folder, stems, sample_rate):
    files = {name: folder / f"{name}.wav" for name in STEM_NAMES}
    unfinished = {name: folder / f"{name}.part" for name in STEM_NAMES}
    try:
        for name, path in unfinished.items():
            write_stem(path, stems[name], sample_rate)
    except Exception:
        for path in unfinished.values():
            path.unlink(missing_ok=True)
        raise
    for name in STEM_NAMES:
        os.replace(unfinished[name], files[name])
    return files

def process_file(path, folder):
    started = time.perf_counter()
    path, folder = Path(path), Path(folder)
    validate_file(path)
    if path.resolve() in [(folder / f"{name}.wav").resolve() for name in STEM_NAMES]:
        raise ValidationError("overwrite", "The stems would replace your song. Choose another folder.")
    audio, sample_rate = read_audio(path)
    folder.mkdir(parents=True, exist_ok=True)
    files = save_stems(folder, separate(audio, sample_rate), sample_rate)
    return JobResult(
        files=files,
        seconds=audio.shape[1] / sample_rate,
        took=time.perf_counter() - started,
        warnings=warnings_for(audio),
    )
