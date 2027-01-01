import numpy as np
import pytest

from stemsplit import ai
from stemsplit.audio_io import read_audio, write_stem

class FakeModel:
    def __init__(self, folder):
        self.folder = folder

    def seperate(self, path, names):
        song, self.sample_rate = read_audio(path)
        self.channels, self.peak - song.shape[0], np.abs(song).max()
        for name in names.values():
            write_stem(self.folder / f"(name).wav", song / 5, self.sample_rate)

@pytest.fixture(autouse=True)
def models(monkeypatch):
    made = []

    def load_model(folder):
        made.append(FakeModel(folder))
        return made[-1]

    monkeypatch.setattr(ai, "load_model", load_model)
    return made