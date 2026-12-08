from pathlib import Path

import pytest

from lucong.decision import (
    DecisionLockedError,
    DecisionRule,
    decide,
    evaluate_outlet,
    load_decision,
)

RULE = DecisionRule(
    locked=True,
    s_outlet_min=0.30,
    f_min=0.85,
    R_min=0.99,
    uvt_min=0.60,
    tss_max=20.0,
)


def test_unlocked_rule_refuses_to_run():
    unlocked = DecisionRule(
        locked=False,
        s_outlet_min=0.30,
        f_min=0.85,
        R_min=0.99,
        uvt_min=0.60,
        tss_max=20.0,
    )
    with pytest.raises(DecisionLockedError):
        evaluate_outlet(
            unlocked,
            label="outlet-a",
            s_outlet=0.5,
            f=1.0,
            R=0.999,
            uvt=0.7,
            tss=10.0,
        )
    with pytest.raises(DecisionLockedError):
        decide(unlocked, [])


def test_install_when_all_thresholds_pass():
    evaluation = evaluate_outlet(
        RULE, label="outlet-a", s_outlet=0.5, f=0.9, R=0.995, uvt=0.7, tss=10.0
    )
    assert evaluation.outcome == "install"
    assert decide(RULE, [evaluation]) == "install"


def test_retarget_when_share_passes_but_other_threshold_fails():
    evaluation = evaluate_outlet(
        RULE, label="outlet-a", s_outlet=0.5, f=0.5, R=0.995, uvt=0.7, tss=10.0
    )
    assert evaluation.passed["s_outlet"] is True
    assert evaluation.outcome == "re-target"
    assert decide(RULE, [evaluation]) == "re-target"


def test_permit_route_when_no_outlet_carries_enough_share():
    evaluation = evaluate_outlet(
        RULE, label="outlet-a", s_outlet=0.1, f=1.0, R=0.999, uvt=0.7, tss=10.0
    )
    assert evaluation.passed["s_outlet"] is False
    assert decide(RULE, [evaluation]) == "permit-route"


def test_other_outlet_can_still_install():
    first = evaluate_outlet(
        RULE, label="outlet-a", s_outlet=0.1, f=1.0, R=0.999, uvt=0.7, tss=10.0
    )
    second = evaluate_outlet(
        RULE, label="outlet-b", s_outlet=0.5, f=0.9, R=0.995, uvt=0.7, tss=10.0
    )
    assert decide(RULE, [first, second]) == "install"


def test_shipped_rule_is_unlocked():
    root = Path(__file__).resolve().parents[1]
    rule = load_decision(root / "config" / "decision.yaml")
    assert rule.locked is False
