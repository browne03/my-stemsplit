import numpy as np
import pytest

from stemsplit.audio_io import read_audio, write_stem
from stemsplit.demo_audio import make_demo_song
from stemsplit.validation import ValidationError

def test_read_back(tmp_path):
    song = make_demo_song(1.0)
    write_stem(tmp_path / "song.wav", song, 44_100)
    audio, sample_rate = read_audio(tmp_path / "song.wav")
    assert sample_rate == 44_100
    assert np.array_equal(audio, song)

def test_loud_stems_are_not_clipped(tmp_path):
    loud = 1.5 * np.ones((2, 44_100), dtype=np.float32)
    write_stem(tmp_path / "loud.wav", loud, 44_100)
    assert read_audio(tmp_path / "loud.wav")[0].max() == 1.5
    
def test_a_file_with_invalid_samples_is_refused(tmp_path):
    song = make_demo_song(1.0)
    song[0, 100] = np.nan
    write_stem(tmp_path / "bad.wav", song, 44_100)
    with pytest.raises(ValidationError, match="invalid samples"):
        read_audio(tmp_path / "bad.wav")

def test_a_damaged_file_is_refused(tmp_path):
    (tmp_path / "broken.wav").write_bytes(b"RIFF\x24\x00\x00\x00WAVE and then nonsense")
    with pytest.raises(ValidationError, match="damaged"):
        read_audio(tmp_path / "broken.wav")