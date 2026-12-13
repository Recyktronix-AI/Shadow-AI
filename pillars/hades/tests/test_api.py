"""Tests of the HADES HTTP API (no model, no network)."""

import pytest
from fastapi.testclient import TestClient

from hades_api import app


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "pillar": "hades"}


def test_cerber_endpoint_serves_twelve_workers(client):
    data = client.get("/api/cerber/workers").json()
    assert len(data["workers"]) == 12
    assert data["totals"]["workers_total"] == 12


def test_minos_and_chronos_endpoints(client):
    assert client.get("/api/minos/pool").status_code == 200
    assert client.get("/api/chronos/price").status_code == 200
    assert client.get("/api/chronos/wallet").status_code == 200


def test_pluton_and_erynie_endpoints(client):
    assert client.get("/api/pluton/profit").status_code == 200
    assert client.get("/api/erynie/alerts").status_code == 200


def test_lethes_report_periods(client):
    assert client.get("/api/lethes/report/day").status_code == 200
    assert client.get("/api/lethes/report/week").status_code == 200
    assert client.get("/api/lethes/report/hour").status_code == 400


def test_api_key_is_enforced_when_set(client, monkeypatch):
    monkeypatch.setenv("SHADOW_API_KEY", "secret-demo-key")
    assert client.get("/api/cerber/workers").status_code == 401
    assert (
        client.get("/api/cerber/workers", headers={"X-Shadow-Key": "secret-demo-key"}).status_code
        == 200
    )


def test_ask_is_unavailable_without_api_key(client, monkeypatch):
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    response = client.post("/api/ask", json={"question": "Stan koparek?"})
    assert response.status_code == 503
