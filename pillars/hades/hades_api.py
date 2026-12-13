"""HTTP face of the HADES pillar.

The rest of Shadow (AGORA, AREOPAG, MOUSEION, OIKOS, KENTRON) talks to HADES
over REST. Data endpoints (`/api/*`) serve measurements and calculations without
a model. `POST /api/ask` additionally runs the full six-persona agent and needs
MISTRAL_API_KEY in the environment. When SHADOW_API_KEY is set, every /api
endpoint requires the same value in the X-Shadow-Key header."""

import os

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from mistralai import agents

from hades.tools import (
    build_report,
    calculate_profit,
    check_alerts,
    get_btc_price,
    get_pool_stats,
    get_wallet,
    get_workers_status,
)

app = FastAPI(
    title="HADES API",
    description="Pillar 6 of Shadow-AI: ShadowMining infrastructure and mining.",
    version="0.1.0",
)


def require_key(x_shadow_key: str | None = Header(default=None)) -> None:
    expected = os.environ.get("SHADOW_API_KEY")
    if expected and x_shadow_key != expected:
        raise HTTPException(status_code=401, detail="missing or wrong X-Shadow-Key header")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "pillar": "hades"}


@app.get("/api/cerber/workers", dependencies=[Depends(require_key)])
async def cerber_workers() -> dict:
    """State of the 12 workers: temperature, fans, power, uptime."""
    return await get_workers_status()


@app.get("/api/minos/pool", dependencies=[Depends(require_key)])
async def minos_pool() -> dict:
    """Achieved hashrate vs declared, rejected and stale ratios."""
    return await get_pool_stats()


@app.get("/api/chronos/price", dependencies=[Depends(require_key)])
async def chronos_price() -> dict:
    """BTC price in USD, with source."""
    return await get_btc_price()


@app.get("/api/chronos/wallet", dependencies=[Depends(require_key)])
async def chronos_wallet() -> dict:
    """Simulated wallet: balance, earnings, payouts."""
    return await get_wallet()


@app.get("/api/pluton/profit", dependencies=[Depends(require_key)])
async def pluton_profit() -> dict:
    """Last 24 h: revenue minus pool fee and energy, in PLN."""
    return await calculate_profit()


@app.get("/api/erynie/alerts", dependencies=[Depends(require_key)])
async def erynie_alerts() -> dict:
    """Active alerts: offline workers, high temperature, hashrate drops."""
    return await check_alerts()


@app.get("/api/lethes/report/{period}", dependencies=[Depends(require_key)])
async def lethes_report(period: str) -> dict:
    """Report for 'day', 'week' or 'month'."""
    try:
        return await build_report(period)
    except agents.ToolError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


class Ask(BaseModel):
    question: str


@app.post("/api/ask", dependencies=[Depends(require_key)])
async def ask(body: Ask) -> dict:
    """Full conversation with the HADES agent; routes to the right persona."""
    if not os.environ.get("MISTRAL_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="MISTRAL_API_KEY is not set: data endpoints work, model chat is unavailable",
        )
    from main import hades

    state = await hades.run(body.question)
    if isinstance(state, agents.Completed):
        return {"outcome": "completed", "answer": state.text}
    raise HTTPException(status_code=502, detail=f"turn ended with outcome: {state}")
