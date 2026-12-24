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