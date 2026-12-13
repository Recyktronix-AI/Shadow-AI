"""Tools of the HADES personas. Every number the personas report comes from
these functions — the models never invent measurements."""

import json
import time
import urllib.request

from mistralai import agents

from hades import metrics, simulator
from hades.config import COINGECKO_URL, FALLBACK_BTC_USD, PERIOD_HOURS, TICK_SECONDS
_LAST_PRICE: dict = {}


def _current_tick() -> int:
    return int(time.time() // TICK_SECONDS)


@agents.tool
async def get_workers_status() -> dict:
    """State of the 12 demo mining workers: temperature, fans, power, uptime (Cerber)."""
    tick = _current_tick()
    workers = simulator.snapshot(tick)
    return {"tick": tick, "workers": workers, "totals": metrics.totals(workers)}


@agents.tool
async def get_pool_stats() -> dict:
    """Pool-side statistics: achieved hashrate vs declared, rejected and stale share ratios (Minos)."""
    tick = _current_tick()
    workers = simulator.snapshot(tick)
    return {"tick": tick, "pool_quality": metrics.pool_quality(workers)}


@agents.tool
async def get_btc_price() -> dict:
    """Current BTC price in USD from CoinGecko, falling back to the last known price (Chronos)."""
    try:
        with urllib.request.urlopen(COINGECKO_URL, timeout=5) as response:
            data = json.load(response)
        price = float(data["bitcoin"]["usd"])
        _LAST_PRICE["usd"] = price
        return {"price_usd": price, "source": "coingecko"}
    except Exception:
        if "usd" in _LAST_PRICE:
            return {"price_usd": _LAST_PRICE["usd"], "source": "last_known"}
        return {"price_usd": FALLBACK_BTC_USD, "source": "demo_fallback"}


@agents.tool
async def get_wallet() -> dict:
    """Simulated mining wallet: balance, earnings and payout history (Chronos)."""
    return simulator.wallet(_current_tick())


@agents.tool
async def calculate_profit() -> dict:
    """Profit for the last 24 hours: revenue minus pool fee and energy cost, in PLN (Pluton)."""
    tick = _current_tick()
    workers = simulator.snapshot(tick)
    price = (await get_btc_price())["price_usd"]
    earned = simulator.wallet(tick)["earn_rate_btc_per_day"]
    return metrics.profit(workers, earned, price, 24)


@agents.tool
async def check_alerts() -> dict:
    """Active alerts: temperature above threshold, hashrate drop, workers offline (Erynie)."""
    tick = _current_tick()
    workers = simulator.snapshot(tick)
    return {"tick": tick, "alerts": metrics.evaluate_alerts(workers)}


@agents.tool
async def build_report(period: str) -> dict:
    """Report for a period: 'day', 'week' or 'month' (Lethes)."""
    if period not in PERIOD_HOURS:
        raise agents.ToolError(f"unknown period '{period}': use day, week or month")
    tick = _current_tick()
    workers = simulator.snapshot(tick)
    price = (await get_btc_price())["price_usd"]
    return metrics.report(workers, tick, simulator.wallet(tick), price, period)
