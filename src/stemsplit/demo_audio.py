"""A made-up song whose true stems are known, for tests and for trying the app."""
import numpy as np
def make_demo_parts(seconds=8.0, sample_rate=44_100):
    """Return the four true stems, each shaped (2, samples)."""
    samples = int(seconds * sample_rate)
    time = np.arange(samples) / sample_rate
    vocals = 0.17 * np.sin(2 * np.pi * 440 * time)
    bass = 0.17 * np.sin(2 * np.pi * 55 * time)
    guitar = 0.14 * np.sin(2 * np.pi * 660 * time)
    drums = np.zeros(samples)
    noise = np.random.default_rng(seed=7)  # a fixed seed gives the same "random" noise every time
    hit = int(0.004 * sample_rate)
    for start in range(0, samples - hit, sample_rate // 2):  # two hits a second
        drums[start:start + hit] = noise.uniform(-0.4, 0.4, hit)
        silence = np.zeros(samples)
        return {
        "vocals": np.stack([vocals, vocals]).astype(np.float32),
        "drums": np.stack([drums, drums]).astype(np.float32),
        "bass": np.stack([bass, bass]).astype(np.float32),
        "other": np.stack([guitar, silence]).astype(np.float32),
        }
def make_demo_song(seconds=8.0, sample_rate=44_100):
    """Return the four parts mixed together."""
    return sum(make_demo_parts(seconds, sample_rate).values())