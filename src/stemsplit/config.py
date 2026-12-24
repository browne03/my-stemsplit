"""The app's limits, all in one place."""
ALLOWED_EXTENSIONS = (".mp3", ".wav")
#: The biggest file accepted, in bytes (256 MB).
MAX_FILE_BYTES = 256 * 1024 * 1024
#: The shortest and longest songs accepted, in seconds.
MIN_SECONDS = 1.0
MAX_SECONDS = 600.0
#: The sample rates accepted, in samples per second.
MIN_SAMPLE_RATE = 8_000
MAX_SAMPLE_RATE = 192_000
#: The most samples per channel. Memory use depends on this: 10 minutes at 48,000.
MAX_SAMPLES = 600 * 48_000