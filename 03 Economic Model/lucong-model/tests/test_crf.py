import pytest

from lucong.crf import crf


def test_reference_values():
    assert crf(0.10, 10) == pytest.approx(0.16275, abs=1e-5)
    assert crf(0.02, 10) == pytest.approx(0.11133, abs=1e-5)
    assert crf(0.05, 10) == pytest.approx(0.12950, abs=1e-5)


def test_zero_rate_is_one_over_n():
    assert crf(0.0, 10) == pytest.approx(0.1)
    assert crf(1e-12, 10) == pytest.approx(0.1, rel=1e-8)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        crf(-0.01, 10)
    with pytest.raises(ValueError):
        crf(0.10, 0)
    with pytest.raises(ValueError):
        crf(0.10, 2.5)
    with pytest.raises(ValueError):
        crf(float("nan"), 10)
