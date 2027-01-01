import numpy as np
import pytest

from stemsplit import STEM_NAMES
from stemsplit.audio_io import read_audio, write_stem
from stemsplit.demo_audio import make_demo_song
from stemsplit.service import process_file
from stemsplit.validation import ValidationError

@pytest.fixture
def song(tmp_path):
    write_stem(tmp_path / "song.wav", make_demo_song(1.0), 44_100)
    return tmp_path / "song.wav"

def test_stem_split(song, tmp_path):
    result = process_file(song, tmp_path / "stems")
    assert set(result.files) == set(STEM_NAMES)
    total = sum(read_audio(path)[0] for path in result.files.values())
    assert np.allclose(total, read_audio(song)[0], atol=1e-5)
    assert result.seconds == 1.0

def test_bad_file(tmp_path):
    (tmp_path / "photo.mp3").write_bytes(b"\xff\xd8\xff\xe0 not music")
    with pytest.raises(ValidationError):
        process_file(tmp_path / "photo.mp3", tmp_path / "stems")
    assert not (tmp_path / "stems").exists()