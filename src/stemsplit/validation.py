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