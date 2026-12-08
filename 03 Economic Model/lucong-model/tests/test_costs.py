import pytest

from lucong.costs import CostLine, annualised_cost, quote_stats
from lucong.crf import crf


def test_two_line_hand_calculation():
    capex = [
        CostLine(name="reactor", value=1000.0, life_years=10),
        CostLine(name="lamps", value=500.0, life_years=5),
    ]
    opex = [CostLine(name="power", value=100.0), CostLine(name="lab", value=50.0)]

    result = annualised_cost(capex, opex, contingency=0.10, sdr=0.10)

    expected = (
        1000.0 * 1.10 * crf(0.10, 10)
        + 500.0 * 1.10 * crf(0.10, 5)
        + 150.0
    )
    assert result.annual_total == pytest.approx(expected)
    assert result.annual_total == pytest.approx(474.1085488, rel=1e-9)
    assert result.capex_total == pytest.approx(1500.0)
    assert result.contingency_amount == pytest.approx(150.0)
    assert result.opex_total == pytest.approx(150.0)


def test_contingency_applies_to_capex_only():
    capex = [CostLine(name="reactor", value=1000.0, life_years=10)]
    opex = [CostLine(name="power", value=100.0)]

    without = annualised_cost(capex, opex, contingency=0.0, sdr=0.10)
    with_cont = annualised_cost(capex, opex, contingency=0.10, sdr=0.10)

    expected_difference = 1000.0 * 0.10 * crf(0.10, 10)
    assert with_cont.annual_total - without.annual_total == pytest.approx(expected_difference)
    assert with_cont.opex_total == without.opex_total == pytest.approx(100.0)


def test_quote_aggregation():
    stats = quote_stats([120.0, 100.0, 160.0])
    assert stats == {"min": 100.0, "mid": 120.0, "max": 160.0}


def test_validation():
    with pytest.raises(ValueError):
        annualised_cost([CostLine(name="x", value=100.0)], [], 0.1, 0.1)
    with pytest.raises(ValueError):
        annualised_cost([], [CostLine(name="x", value=100.0)], -0.1, 0.1)
    with pytest.raises(ValueError):
        annualised_cost([], [CostLine(name="x", value=100.0)], 0.1, -0.1)
    with pytest.raises(ValueError):
        quote_stats([])
