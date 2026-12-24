import numpy as np
from stemsplit import STEM_NAMES
from stemsplit.demo_audio import make_demo_parts, make_demo_song
def test_there_is_one_part_for_every_stem():
    assert set(make_demo_parts(1.0)) == set(STEM_NAMES)
def test_the_song_is_stereo_and_the_right_length():
    assert make_demo_song(2.0, sample_rate=48_000).shape == (2, 96_000)
def test_the_song_is_not_too_loud():
    assert np.abs(make_demo_song()).max() < 1.0
def test_it_is_the_same_every_time():
    assert np.array_equal(make_demo_song(1.0), make_demo_song(1.0))