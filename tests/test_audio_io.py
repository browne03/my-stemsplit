import numpy as np

from stemsplit.audio_io import read_audio, write_stem
from stemsplit.demo_audio import make_demo_song

def test_read_back(tmp_path):
    song = make_demo_song(1.0)
    write_stem(tmp_path / "song.wav", song, 44_100)
    audio, sample_rate = read_audio(tmp_path / "song.wav")
    assert sample_rate == 44_100
    assert np.array_equal(audio, song)

def test_clipping(tmp_path):
    loud = 1.5 * np.ones((2,1000), dtype = np.float32)
    write_stem(tmp_path / "loud.wav", loud, 44_100)
    assert read_audio(tmp_path / "loud.wav")[0].max() == 1.5