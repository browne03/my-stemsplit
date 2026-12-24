from pathlib import Path
from . import config

class ValidationError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code

def validate_name(name):
    extension = Path(name).suffix.lower()
    if extension not in config.ALLOWED_EXTENSIONS:
        raise ValidationError("wrong_type", "Only MP3 and WAV files can be split.")
    return extension

def validate_size(size):
    if size == 0:
        raise ValidationError("empty", "The file is empty.")
    if size > config.MAX_FILE_BYTES:
        limit = config.MAX_FILE_BYTES // (1024 * 1024)
        raise ValidationError("too_big",  f"Files can be up to {limit} MB.")
    
def sniff(header):
    if header[:4] == b"RIFF" and header[8:12] == b"WAVE":
        return ".wav"
    if header[:3] == b"ID3":
        return ".mp3"
    if len(header) > 1 and header[0] == 0xFF and header[1] & 0xE6 == 0xE2:
        return ".mp3"
    return None

def validate_file(path):
    path = Path(path)
    extension = validate_name(path.name)
    validate_size(path.stat().st_size)
    with path.open("rb") as file:
        header = file.read(12)
    if sniff(header) != extension:
        raise ValidationError("disguised", f"This isn't really {extension[1:].upper()} audio.")

def validate_audio(channels, samples, sample_rate):
    if channels not in (1, 2):
        raise ValidationError("channels", "Only mono and stereo songs can be split.")
    if not config.MIN_SAMPLE_RATE <= sample_rate <= config.MAX_SAMPLE_RATE:
        raise ValidationError("sample_rate", f"A sample rate of {sample_rate} Hz isn't supported.")
    if samples < config.MIN_SECONDS * sample_rate:
        raise ValidationError("too_short", f"Songs must last at least {config.MIN_SECONDS:g} second.")
    if samples > config.MAX_SECONDS * sample_rate or samples > config.MAX_SAMPLES:
        raise ValidationError("too_long", f"Songs can be up to {config.MAX_SECONDS / 60:g} minutes long.")