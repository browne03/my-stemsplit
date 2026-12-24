import pytest

from stemsplit import config
from stemsplit.audio_io import write_stem
from stemsplit.demo_audio import make_demo_song
from stemsplit.validation import (
    ValidationError,
    sniff,
    validate_audio,
    validate_file,
    validate_name,
    validate_size,
)

def refusal(check, *args):
    with pytest.raises(ValidationError) as caught:
        check(*args)
    return caught.value.code

@pytest.mark.parametrize("name", ["song.mp3", "song.wav", "LOUD.WAV", "my.best.song.mp3"])
def test_accepted_name(name):
    assert validate_name(name) in config.ALLOWED_EXTENSIONS

@pytest.mark.parametrize("name", ["song.flac", "song.mp3.exe", "song", "", ".mp3"])
def test_bad_name(name):
    assert refusal(validate_name, name) == "wrong_type"

@pytest.mark.parametrize("size", [1, config.MAX_FILE_BYTES - 1, config.MAX_FILE_BYTES])
def test_limit_size(size):
    validate_size(size)

def test_one_byte_too_many_refused():
    assert refusal(validate_size, config.MAX_FILE_BYTES + 1) == "too_big"

def test_an_empty_file_refused():
    assert refusal(validate_size, 0) == "empty"

@pytest.mark.parametrize("header, expected", [
    (b"RIFF\x24\x00\x00\x00WAVE", ".wav"),
    (b"RIFF\x24\x00\x00\x00AVI ", None),  # a video: same start, different type
    (b"ID3\x04\x00\x00\x00\x00\x00\x00\x00\x00", ".mp3"),
    (b"\xff\xfb\x90\x00", ".mp3"),
    (b"\xff\xd8\xff\xe0", None),  # a JPEG photo
    (b"", None),
])

def test_the_real_type_is_recognised(header, expected):
    assert sniff(header) == expected

def test_a_real_wav_is_accepted(tmp_path):
    write_stem(tmp_path / "song.wav", make_demo_song(1.0), 44_100)
    validate_file(tmp_path / "song.wav")

def test_a_renamed_file_is_refused(tmp_path):
    write_stem(tmp_path / "song.mp3", make_demo_song(1.0), 44_100)  # a WAV called .mp3
    assert refusal(validate_file, tmp_path / "song.mp3") == "disguised"

@pytest.mark.parametrize("channels, samples, sample_rate", [
    (1, 44_100, 44_100),             
    (2, 600 * 44_100, 44_100),       
    (2, 8_000, 8_000),               
    (2, 192_000, 192_000),           
])

def test_audio_at_the_limits_is_accepted(channels, samples, sample_rate):
    validate_audio(channels, samples, sample_rate)

@pytest.mark.parametrize("channels, samples, sample_rate, code", [
    (0, 44_100, 44_100, "channels"),
    (3, 44_100, 44_100, "channels"),
    (2, 44_099, 44_100, "too_short"),
    (2, 600 * 44_100 + 1, 44_100, "too_long"),
    (2, config.MAX_SAMPLES + 1, 192_000, "too_long"),  # under 10 minutes, but too much memory
    (2, 44_100, 7_999, "sample_rate"),
    (2, 400_000, 192_001, "sample_rate"),
])

def test_audio_past_the_limits_is_refused(channels, samples, sample_rate, code):
    assert refusal(validate_audio, channels, samples, sample_rate) == code