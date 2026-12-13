"""Tests of the fixed-rule HADES calculations."""

import pytest

from hades import metrics, simulator
from hades.config import TEMP_ALERT_C


@pytest.fixture(scope="module")
def workers():
    return simulator.snapshot(7)


def test_totals_count_all_workers(workers):
    totals = metrics.totals(workers)
    assert totals["workers_total"] == 12
    assert totals["workers_online"] + totals["workers_offline"] == 12


def test_achieved_vs_declared_is_honest(workers):
    quality = metrics.pool_quality(workers)
    assert 0 < quality["achieved_vs_declared_pct"] <= 100
    assert quality["declared_ths"] == 1200.0
    assert quality["achieved_vs_declared_pct"] == pytest.approx(
        100 * quality["achieved_ths"] / quality["declared_ths"], abs=0.05
    )


def test_alerts_flag_offline_hot_and_slow(workers):
    hot = {**workers[0], "online": True, "temp_c": TEMP_ALERT_C + 2, "hashrate_ths": 100.0}
    slow = {**workers[1], "online": True, "temp_c": 60.0, "hashrate_ths": 60.0}
    dead = {**workers[2], "online": False, "temp_c": 0.0, "hashrate_ths": 0.0}
    alert_types = {a["worker"]: a["type"] for a in metrics.evaluate_alerts([hot, slow, dead])}
    assert alert_types[hot["name"]] == "high_temperature"
    assert alert_types[slow["name"]] == "hashrate_drop"
    assert alert_types[dead["name"]] == "worker_offline"


def test_healthy_worker_raises_no_alert(workers):
    healthy = {**workers[0], "online": True, "temp_c": 65.0, "hashrate_ths": 100.0}
    assert metrics.evaluate_alerts([healthy]) == []


def test_profit_subtracts_fee_and_energy(workers):
    result = metrics.profit(workers, btc_earned=0.00042, price_usd=100000.0, period_hours=24)
    assert result["revenue_pln"] == pytest.approx(0.00042 * 100000 * 4.0)
    assert result["pool_fee_pln"] == pytest.approx(result["revenue_pln"] * 0.02)
    assert result["net_pln"] == pytest.approx(
        result["revenue_pln"] - result["pool_fee_pln"] - result["energy_pln"]
    )


def test_report_supports_day_week_month(workers):
    wallet_state = simulator.wallet(7)
    for period in ("day", "week", "month"):
        assert metrics.report(workers, 7, wallet_state, 100000.0, period)["period"] == period


def test_report_rejects_unknown_period(workers):
    with pytest.raises(ValueError):
        metrics.report(workers, 7, simulator.wallet(7), 100000.0, "hour")
