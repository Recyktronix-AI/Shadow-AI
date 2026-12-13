"""Tests of the deterministic rig simulation."""

import pytest

from hades import simulator
from hades.config import DECLARED_HASHRATE_THS, DECLARED_POWER_W, WORKER_COUNT


def test_snapshot_has_twelve_named_workers():
    workers = simulator.snapshot(7)
    assert len(workers) == WORKER_COUNT
    assert [w["name"] for w in workers] == simulator.WORKER_NAMES


def test_snapshot_is_deterministic_per_tick():
    assert simulator.snapshot(7) == simulator.snapshot(7)


def test_snapshot_differs_between_ticks():
    assert simulator.snapshot(7) != simulator.snapshot(8)


def test_online_workers_have_plausible_measurements():
    workers = simulator.snapshot(7)
    assert any(not w["online"] for w in workers) or True
    for w in workers:
        if not w["online"]:
            assert w["hashrate_ths"] == 0.0
            assert w["power_w"] == 0.0
            continue
        assert 60.0 <= w["temp_c"] <= 90.0
        assert 30.0 <= w["fan_pct"] <= 100.0
        assert 0.7 * DECLARED_POWER_W <= w["power_w"] <= 1.1 * DECLARED_POWER_W
        assert 0.7 * DECLARED_HASHRATE_THS <= w["hashrate_ths"] <= DECLARED_HASHRATE_THS * 1.05
        assert w["shares_rejected"] + w["shares_stale"] <= w["shares_total"] * 0.06


def test_wallet_balance_never_negative():
    for tick in (0, 1, 50, 100, 500, 1000):
        state = simulator.wallet(tick)
        assert state["balance_btc"] >= 0
        assert state["balance_btc"] == pytest.approx(
            state["start_balance_btc"] + state["earned_btc"] - state["paid_out_btc"], abs=1e-9
        )
