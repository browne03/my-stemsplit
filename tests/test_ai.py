import sys

import numpy as np
import pytest

from stemsplit import STEM_NAMES, ai 
from stemsplit.ai import load_model
from stemsplit.demo_audio import make_demo_song
from stemsplit.validation import ValidationError

@pytest.mark.parametrize("sample_rate", [22_050, 44_100, 48_000])
@pytest.mark.parametrize("channels", [1, 2])
def test_the_stems_add_up_to_the_song(sample_rate, channels):
    song = make_demo_song(2.0, sample_rate)[:channels]
    stems = ai.separate(song, sample_rate)
    assert set(stems) == set(STEM_NAMES)
    assert all(stem.shape == song.shape for stem in stems.values())
    assert np.allclose(sum(stems.values()), song, atol=1e-5)

@pytest.mark.parametrize("volume", [0.001, 1, 5])
def test_the_model_always_gets_what_it_expects(models, volume):
    ai.separate(volume * make_demo_song(2.0, 48_000)[:1], 48_000)
    assert models[0].sample_rate == 44_100
    assert models[0].channels == 2
    assert models[0].peak == pytest.approx(0.5, abs=0.05)

def test_silence_never_reaches_the_model(models):
    silence = np.zeros((2, 44_100), dtype=np.float32)
    assert not any(stem.any() for stem in ai.separate(silence, 44_100).values())
    assert models == []
    assert "silent" in ai.warnings_for(silence)[0]
    
def test_without_the_ai_libraries_the_message_says_what_to_do(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "audio_separator.separator", None)  # now it can't be imported
    with pytest.raises(ValidationError, match="requirements-app.txt"):
        load_model(tmp_path)