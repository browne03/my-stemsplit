import numpy as np
import pytest

from stemsplit import STEM_NAMES, service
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

def test_if_one_stem_fails_the_old_ones_are_untouched(song, tmp_path, monkeypatch):
    folder = tmp_path / "stems"
    folder.mkdir()
    (folder / "vocals.wav").write_text("from last time")

    def full_disk(path, audio, sample_rate):
        if path.name.startswith("bass"):
            raise OSError("No space left on device")
        write_stem(path, audio, sample_rate)

    monkeypatch.setattr(service, "write_stem", full_disk)
    with pytest.raises(OSError):
        process_file(song, folder)
    assert [path.name for path in folder.iterdir()] == ["vocals.wav"]
    assert (folder / "vocals.wav").read_text() == "from last time"


def test_the_song_itself_is_never_overwritten(song, tmp_path):
    vocals = song.rename(tmp_path / "vocals.wav")
    before = vocals.read_bytes()
    with pytest.raises(ValidationError, match="replace your song"):
        process_file(vocals, tmp_path)
    assert vocals.read_bytes() == before