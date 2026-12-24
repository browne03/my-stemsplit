import re

import stemsplit

def test_version_looks_like_a_version():
    assert re.fullmatch(r"\d+\.\d+\.\d+", stemsplit.__version__)
    
def test_there_are_four_different_stems():
    assert len(set(stemsplit.STEM_NAMES)) == 4