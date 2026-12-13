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
uv run pytest             # testy logiki (bez klucza i bez sieci)
uv run --env-file .env python main.py     # scenariusz demo: pełny przegląd
uv run --env-file .env mistral agents chat # rozmowa z HADES i personami
```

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
