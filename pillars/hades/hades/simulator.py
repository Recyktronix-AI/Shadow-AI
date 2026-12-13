"""Deterministic simulation of the 12 demo workers.

The state is stable inside one 15-minute tick, so every persona asking in the
same window sees the same rig. Replacing this module with real pool and miner
APIs is the only change needed to go live."""

import random

from hades.config import (
    DECLARED_HASHRATE_THS,
    DECLARED_POWER_W,
    TICK_SECONDS,
    WORKER_COUNT,
)

SIM_SEED = 20260101

WORKER_NAMES = [f"shadow-w{i:02d}" for i in range(1, WORKER_COUNT + 1)]


def snapshot(tick: int) -> list[dict]:
    rng = random.Random(SIM_SEED + tick)
    workers = []
    for name in WORKER_NAMES:
        worker = {
            "name": name,
            "online": rng.random() > 0.04,
            "temp_c": 0.0,
            "fan_pct": 0.0,
            "power_w": 0.0,
            "hashrate_ths": 0.0,
            "shares_total": 0,
            "shares_rejected": 0,
            "shares_stale": 0,
            "uptime_hours": 0.0,
        }
        if worker["online"]:
            worker["temp_c"] = round(rng.uniform(62.0, 89.5), 1)
            worker["fan_pct"] = round(min(100.0, max(30.0, worker["temp_c"] + rng.uniform(-15.0, 10.0))), 1)
            worker["power_w"] = round(DECLARED_POWER_W * rng.uniform(0.90, 1.06), 1)
            worker["hashrate_ths"] = round(DECLARED_HASHRATE_THS * rng.uniform(0.78, 1.02), 2)
            worker["shares_total"] = rng.randint(8000, 12000)
            worker["shares_rejected"] = rng.randint(0, int(worker["shares_total"] * 0.03))
            worker["shares_stale"] = rng.randint(0, int(worker["shares_total"] * 0.02))
            worker["uptime_hours"] = round(rng.uniform(1.0, 720.0), 1)
        workers.append(worker)
    return workers


def wallet(tick: int) -> dict:
    from hades.config import EARN_RATE_BTC_PER_DAY, START_BALANCE_BTC

    hours = tick * (TICK_SECONDS / 3600)
    earned_btc = round(EARN_RATE_BTC_PER_DAY * hours / 24, 8)
    payout_tick_step = 96
    payouts = []
    paid_out = 0.0
    for payout_index in range(1, int(tick // payout_tick_step) + 1):
        amount = round(0.00040 + payout_index * 0.00001, 8)
        payouts.append({"tick": payout_index * payout_tick_step, "amount_btc": amount})
        paid_out += amount
    return {
        "start_balance_btc": START_BALANCE_BTC,
        "earned_btc": earned_btc,
        "paid_out_btc": round(paid_out, 8),
        "balance_btc": round(START_BALANCE_BTC + earned_btc - paid_out, 8),
        "payouts": payouts,
        "earn_rate_btc_per_day": EARN_RATE_BTC_PER_DAY,
    }
