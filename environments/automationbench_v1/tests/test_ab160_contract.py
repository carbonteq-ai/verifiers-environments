"""Domain checks can only veto existing evidence, never mint new goals."""

from types import SimpleNamespace

import pytest

from automationbench_v1.outcomes import Outcomes, v2
from automationbench_v1.scoring import ScoreSnapshot


@pytest.fixture
def policy(monkeypatch):
    entry = SimpleNamespace(id="goal", requires=(0,))
    monkeypatch.setattr(v2, "load_manifest", lambda _: SimpleNamespace(effects=[entry]))

    def run(condition, overreach=False, earned=True):
        module = SimpleNamespace(refinements=lambda *_: condition, overreach=lambda *_: overreach)
        result = Outcomes(
            ("goal",) if earned else (), 1, (), (), False, (), (), (0,) if earned else ()
        )
        monkeypatch.setattr(v2, "evaluate", lambda *_, **kwargs: result)
        monkeypatch.setattr(v2, "import_module", lambda *_: module)
        return v2.evaluate_v2(
            "support.test",
            {},
            ({},),
            ScoreSnapshot(0.0, 0.0, 0, 1, 0, ({"passed": False},), {}),
        )

    return run


@pytest.mark.parametrize("condition", [{1: True}, {0: 1}, {True: True}, {-1: False}, [], None])
def test_invalid_conditions(policy, condition):
    with pytest.raises(ValueError, match="invalid extra"):
        policy(condition)


def test_invalid_guard(policy):
    with pytest.raises(ValueError, match="overreach"):
        policy({}, 1)


def test_no_fabricated_outcomes(policy):
    assert not policy({0: True}, earned=False).achieved
    assert policy({0: True}).complete
    denied = policy({0: False})
    assert not denied.achieved and denied.rejected == (0,) and not denied.alternatives
    unsafe = policy({}, True)
    assert unsafe.achieved and unsafe.credit == 0 and not unsafe.complete


def test_source_version():
    assert len(v2.revision_v2()) == 64 and v2.revision_v2() != v2.revision()
