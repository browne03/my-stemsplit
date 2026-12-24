import pytest

from stemsplit import config
from stemsplit.validation import ValidationError, validate_name, validate_size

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