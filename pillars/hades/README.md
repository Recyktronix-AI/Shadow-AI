# HADES (ShadowMining) — demo

Demo szóstego filaru Shadow-AI: agent HADES z sześcioma personami, działający na
deterministycznych danych symulacyjnych 12 workerów. Bez harmonogramu, bez Slacka,
bez prawdziwego sprzętu — podgląd architektury, która po zakupie koparek przełącza
się na API poola i kolektor lokalny bez zmiany struktury.

## Persony

| Persona | Rola | Narzędzie |
| --- | --- | --- |
| Cerber | strażnik urządzeń | `get_workers_status` |
| Minos | analityk mocy | `get_pool_stats` |
| Chronos | strażnik monet | `get_btc_price`, `get_wallet` |
| Pluton | kalkulator bogactwa | `calculate_profit` |
| Erynie | krytyczne powiadomienia | `check_alerts` |
| Lethes | archiwizacja i raporty | `build_report` |

## Uruchomienie

Wymagane: [uv](https://docs.astral.sh/uv/) oraz klucz `MISTRAL_API_KEY` w pliku `.env`
w tym katalogu (klucz bierze się z [console.mistral.ai/api-keys](https://console.mistral.ai/api-keys)).

```bash
cd pillars/hades
cp .env.example .env      # i wpisz swój klucz
uv sync
uv run pytest             # testy logiki i API (bez klucza i bez sieci)
uv run --env-file .env python main.py     # scenariusz demo: pełny przegląd
uv run --env-file .env mistral agents chat # rozmowa z HADES i personami
uv run uvicorn hades_api:app --port 8300   # mikroserwis HTTP lokalnie
```

## Wdrożenie na serwer (VPS, np. OVH 51.254.213.103)

Dla pozostałych filarów Shadow HADES wystawia REST na porcie 8300. Na świeżym
serwerze Ubuntu/Debian wystarczy jedna komenda (jako root):

```bash
curl -fsSL https://raw.githubusercontent.com/Recyktronix-AI/Shadow-AI/main/pillars/hades/install.sh | bash
```

Instalator sam zainstaluje Dockera, zbuduje obraz, uruchomi kontener
(`--restart unless-stopped`) i **wypisze wygenerowany `HADES_API_KEY`** — zapisz go.
Bez `MISTRAL_API_KEY` kontener działa w trybie danych (endpointy `/api/*`);
rozmowę z agentem włącza ponowne uruchomienie z kluczem (komenda na końcu
wyjścia instalatora).

Co daje serwer:

| Endpoint | Persona | Opis |
| --- | --- | --- |
| `GET /health` | — | status usługi |
| `GET /docs` | — | interaktywna dokumentacja OpenAPI |
| `GET /api/cerber/workers` | Cerber | stan 12 workerów |
| `GET /api/minos/pool` | Minos | hashrate vs deklaracja, rejected/stale |
| `GET /api/chronos/price` · `/api/chronos/wallet` | Chronos | kurs BTC, portfel |
| `GET /api/pluton/profit` | Pluton | zysk 24 h w PLN |
| `GET /api/erynie/alerts` | Erynie | aktywne alerty |
| `GET /api/lethes/report/{period}` | Lethes | raport: `day`/`week`/`month` |
| `POST /api/ask` | HADES | rozmowa: `{"question": "..."}` |

Każdy endpoint `/api/*` wymaga nagłówka `X-Shadow-Key: <HADES_API_KEY>`,
gdy instalator ustawił klucz.

Wywołanie z pozostałych filarów Shadow:

```bash
curl -H "X-Shadow-Key: $HADES_API_KEY" http://51.254.213.103:8300/api/erynie/alerts
```

```python
import requests

HADES = "http://51.254.213.103:8300"
HEADERS = {"X-Shadow-Key": "ZAPISANY_KLUCZ"}

alerts = requests.get(f"{HADES}/api/erynie/alerts", headers=HEADERS).json()
answer = requests.post(f"{HADES}/api/ask", headers=HEADERS,
                       json={"question": "Zrób raport tygodniowy"}).json()
```

Bezpieczeństwo: przed produkcją schowaj port 8300 za reverse proxy z TLS
(nginx/Caddy) i zostaw go w firewallu zamknięty dla świata, otwarty tylko dla
proxy; klucz `HADES_API_KEY` trzymaj w konfiguracji filarów, nie w kodzie.


Przykładowe pytania w rozmowie:

- „Jaki jest stan koparek?" — Cerber
- „Jak mają się TH/s do deklaracji?" — Minos
- „Jaki kurs i ile mamy na portfelu?" — Chronos
- „Ile zarobiliśmy doby?" — Pluton
- „Czy coś wymaga interwencji?" — Erynie
- „Zrób raport tygodniowy." — Lethes

## Parametry demo

Wszystkie stałe (12 workerów, 100 TH/s, 3000 W, 1,20 zł/kWh, 2% opłaty poola,
progi alertów) są w `hades/config.py`. Kurs BTC bierze się z CoinGecko, a gdy
sieć nie odpowiada — z ostatnio znanej ceny lub stałej awaryjnej.

## Droga do produkcji (po zakupie sprzętu)

1. `hades/simulator.py` → dane z API koparek (kolektor w LAN wypycha stan do
   webhooka workflow) i API poola (hashrate, rejected/stale, saldo).
2. Workflow na harmonogramie (co 15 min) uruchamia te same kroki i wysyła alerty
   oraz raporty na Slack (bot token w sekrecie workspace).
3. Kalibracja progów alertów na rzeczywistych temperaturach.
