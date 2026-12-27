from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.rag.budget import DEV, FINAL, Ledger, estimate


def test_shared_limit_is_atomic_across_instances_and_restart(tmp_path):
    def spend(_):
        return Ledger(tmp_path).reserve(DEV, 1_200_000)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(spend, range(2))) == [False, True]
    assert not spend(0)
    Ledger(tmp_path).settle(DEV, 1_200_000, 100)
    assert spend(0)
    assert Ledger(tmp_path).reserve(FINAL, 4_000_000)
    assert not Ledger(tmp_path).reserve(FINAL, 1)


def test_cost_guard(tmp_path):
    assert estimate(FINAL, 4000, 700) == 15000
    assert estimate(DEV, 4000, 700) == 750
    with pytest.raises(ValueError):
        estimate("other", 100, 10)
    (tmp_path / "spend.json").write_text("corrupt", encoding="utf-8")
    with pytest.raises(ValueError):
        Ledger(tmp_path).reserve(DEV, 100)
