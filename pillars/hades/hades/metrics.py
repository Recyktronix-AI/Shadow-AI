"""Fixed-rule calculations shared by the HADES personas."""

from hades.config import (
    DECLARED_HASHRATE_THS,
    ENERGY_PRICE_PLN_PER_KWH,
    HASHRATE_DROP_ALERT_FRACTION,
    POOL_FEE_FRACTION,
    TEMP_ALERT_C,
    USD_PLN_RATE,
    WORKER_COUNT,
)

HOURS_PER_DAY = 24


def totals(workers: list[dict]) -> dict:
    online = [w for w in workers if w["online"]]
    return {
        "workers_total": len(workers),
        "workers_online": len(online),
        "workers_offline": len(workers) - len(online),
        "hashrate_ths": round(sum(w["hashrate_ths"] for w in online), 2),
        "power_w": round(sum(w["power_w"] for w in online), 1),
        "avg_temp_c": round(sum(w["temp_c"] for w in online) / len(online), 1) if online else 0.0,
    }


def pool_quality(workers: list[dict]) -> dict:
    shares = sum(w["shares_total"] for w in workers)
    rejected = sum(w["shares_rejected"] for w in workers)
    stale = sum(w["shares_stale"] for w in workers)
    accepted = shares - rejected - stale
    return {
        "shares_total": shares,
        "shares_accepted": accepted,
        "shares_rejected": rejected,
        "shares_stale": stale,
        "rejected_pct": round(100 * rejected / shares, 2) if shares else 0.0,
        "stale_pct": round(100 * stale / shares, 2) if shares else 0.0,
        "declared_ths": round(DECLARED_HASHRATE_THS * WORKER_COUNT, 1),
        "achieved_ths": totals(workers)["hashrate_ths"],
        "achieved_vs_declared_pct": round(
            100 * totals(workers)["hashrate_ths"] / (DECLARED_HASHRATE_THS * WORKER_COUNT), 1
        ),
    }


def evaluate_alerts(workers: list[dict]) -> list[dict]:
    alerts = []
    declared = DECLARED_HASHRATE_THS
    for w in workers:
        if not w["online"]:
            alerts.append({"worker": w["name"], "type": "worker_offline", "detail": "worker nie odpowiada"})
            continue
        if w["temp_c"] > TEMP_ALERT_C:
            alerts.append(
                {"worker": w["name"], "type": "high_temperature", "detail": f"{w['temp_c']} °C > {TEMP_ALERT_C} °C"}
            )
        if w["hashrate_ths"] < declared * (1 - HASHRATE_DROP_ALERT_FRACTION):
            alerts.append(
                {
                    "worker": w["name"],
                    "type": "hashrate_drop",
                    "detail": f"{w['hashrate_ths']} TH/s < {round(declared * (1 - HASHRATE_DROP_ALERT_FRACTION), 1)} TH/s",
                }
            )
    return alerts


def profit(workers: list[dict], btc_earned: float, price_usd: float, period_hours: float) -> dict:
    power_kw = totals(workers)["power_w"] / 1000
    energy_pln = round(power_kw * period_hours * ENERGY_PRICE_PLN_PER_KWH, 2)
    revenue_pln = round(btc_earned * price_usd * USD_PLN_RATE, 2)
    pool_fee_pln = round(revenue_pln * POOL_FEE_FRACTION, 2)
    net_pln = round(revenue_pln - pool_fee_pln - energy_pln, 2)
    return {
        "period_hours": period_hours,
        "btc_earned": btc_earned,
        "price_usd": price_usd,
        "revenue_pln": revenue_pln,
        "pool_fee_pln": pool_fee_pln,
        "energy_pln": energy_pln,
        "net_pln": net_pln,
        "usd_pln_rate": USD_PLN_RATE,
    }


def report(workers: list[dict], tick: int, wallet_state: dict, price_usd: float, period: str) -> dict:
    from hades.config import PERIOD_HOURS

    if period not in PERIOD_HOURS:
        raise ValueError(f"unknown period: {period}")
    period_hours = PERIOD_HOURS[period]
    earned = round(wallet_state["earn_rate_btc_per_day"] * period_hours / HOURS_PER_DAY, 8)
    return {
        "period": period,
        "totals": totals(workers),
        "pool_quality": pool_quality(workers),
        "alerts": evaluate_alerts(workers),
        "profit": profit(workers, earned, price_usd, period_hours),
        "balance_btc": wallet_state["balance_btc"],
        "price_usd": price_usd,
        "tick": tick,
    }
