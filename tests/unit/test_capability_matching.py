import pytest

def match_capabilities(amb_caps, req_caps):
    if not req_caps:
        return 1.0
    if not amb_caps:
        return 0.0
    match_count = sum(1 for c in req_caps if c in amb_caps)
    return match_count / len(req_caps)

def test_capability_match_full():
    score = match_capabilities(["ALS", "BLS"], ["ALS"])
    assert score == 1.0

def test_capability_match_partial():
    score = match_capabilities(["BLS"], ["ALS", "BLS"])
    assert score < 1.0

def test_capability_match_none_required():
    score = match_capabilities(["BLS"], [])
    assert score == 1.0

def test_capability_match_empty_ambulance():
    score = match_capabilities([], ["ALS"])
    assert score == 0.0
