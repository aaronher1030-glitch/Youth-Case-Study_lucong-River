import pytest

from lucong.load_balance import compute, treated_fraction


def test_zero_share_or_zero_treated_fraction_gives_no_change():
    c0 = 16000.0
    for s, f in ((0.0, 1.0), (0.5, 0.0)):
        result = compute(s, f, 0.999, c0)
        assert result.delta == pytest.approx(0.0)
        assert result.c_end == pytest.approx(c0)
        assert result.pp == pytest.approx(0.0)


def test_end_is_never_negative():
    for s in (0.0, 0.25, 0.5, 1.0):
        for f in (0.0, 0.5, 1.0):
            for r in (0.0, 0.5, 1.0):
                assert compute(s, f, r, 16000.0).c_end >= 0.0


def test_monotonic_in_each_factor():
    c0 = 16000.0
    base = compute(0.4, 0.8, 0.9, c0)
    assert compute(0.5, 0.8, 0.9, c0).delta > base.delta
    assert compute(0.4, 0.9, 0.9, c0).delta > base.delta
    assert compute(0.4, 0.8, 0.99, c0).delta > base.delta


def test_reduction_identity():
    result = compute(0.45, 1.0, 0.99, 16000.0)
    assert result.delta == pytest.approx(0.45 * 1.0 * 0.99)
    assert result.pp == pytest.approx(100.0 * result.delta)
    assert result.c_end == pytest.approx(16000.0 * (1.0 - result.delta))


def test_treated_fraction():
    assert treated_fraction(800.0, 1000.0) == pytest.approx(1.0)
    assert treated_fraction(800.0, 600.0) == pytest.approx(0.75)
    assert treated_fraction(800.0, 0.0) == pytest.approx(0.0)


def test_invalid_values():
    with pytest.raises(ValueError):
        compute(1.5, 1.0, 0.9, 16000.0)
    with pytest.raises(ValueError):
        compute(0.5, -0.1, 0.9, 16000.0)
    with pytest.raises(ValueError):
        compute(0.5, 0.9, 0.9, -1.0)
    with pytest.raises(ValueError):
        treated_fraction(0.0, 100.0)
    with pytest.raises(ValueError):
        treated_fraction(100.0, -1.0)
