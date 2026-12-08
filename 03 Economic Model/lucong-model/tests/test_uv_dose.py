import pytest

from lucong.uv_dose import fit_dose_response, log_reduction

POINTS = [
    [5, 0.8],
    [10, 1.5],
    [20, 2.6],
    [30, 3.2],
    [40, 3.6],
]


def _response():
    return fit_dose_response(
        POINTS,
        uvt_ref=0.60,
        uvt_exponent=1.0,
        tss_ref=10.0,
        tss_beta=0.05,
        uvt_min=0.60,
        tss_max=20.0,
    )


def test_fit_is_positive_and_saturating():
    response = _response()
    assert response.lr_max > 0
    assert response.tau > 0
    assert response.n_points == len(POINTS)


def test_log_reduction_is_non_decreasing_in_dose():
    response = _response()
    values = [log_reduction(dose, 0.70, 10.0, response).lr for dose in (0, 5, 10, 20, 40, 80)]
    assert all(b >= a - 1e-12 for a, b in zip(values, values[1:]))
    assert values[-1] > values[0]


def test_better_water_quality_gives_more_log_reduction():
    response = _response()
    low_uvt = log_reduction(40.0, 0.55, 10.0, response).lr
    high_uvt = log_reduction(40.0, 0.75, 10.0, response).lr
    assert high_uvt > low_uvt

    low_tss = log_reduction(40.0, 0.70, 5.0, response).lr
    high_tss = log_reduction(40.0, 0.70, 18.0, response).lr
    assert high_tss < low_tss


def test_gates_fail_outside_design_basis():
    response = _response()
    assert not log_reduction(40.0, 0.60, 20.0, response).gate_failed
    assert log_reduction(40.0, 0.59, 10.0, response).gate_failed
    assert log_reduction(40.0, 0.70, 20.1, response).gate_failed


def test_validates_inputs():
    response = _response()
    with pytest.raises(ValueError):
        log_reduction(-1.0, 0.7, 10.0, response)
    with pytest.raises(ValueError):
        log_reduction(40.0, 1.2, 10.0, response)
    with pytest.raises(ValueError):
        log_reduction(40.0, 0.7, -1.0, response)
    with pytest.raises(ValueError):
        fit_dose_response([[10, 1.0]])
