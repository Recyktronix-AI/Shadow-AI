# HADES (ShadowMining) — demo

Demo filaru 6 systemu Shadow: 12 wirtualnych workerów, 6 person,
dane w 100% symulacyjne. Zero zależności zewnętrznych (czysty Python 3.8+).

## Uruchomienie

```bash
python demo.py             # raport dobowy (24 h)
python demo.py --tydzien   # horizont tygodniowy (168 h)
python demo.py --seed 7    # powtarzalna symulacja
```

## Persony

| Persona | Rola | Co robi |
| --- | --- | --- |
| **Cerber** | MinerMonitor | temperatura, wentylatory, moc, uptime |
| **Minos** | HashrateAnalytics | TH/s vs deklaracja, rejected/stale, słabe workery |
| **Chronos** | CoinTracker | saldo symulacyjne, kursy, wypłaty |
| **Pluton** | ProfitCalculator | przychód − energia − opłata poola |
| **Erynie** | AlertMaster | progi temperatury i spadku hashrate |
| **Lethes** | ReportMaster | raport zbiorczy (dzień / tydzień / miesiąc) |

## Co dalej (po zakupie koparek)

Źródło danych podmieniamy na API poola + kolektor lokalny
(temperatury/hashrate z API koparek) — architektura i persony
zostają bez zmian, zmienia się tylko warstwa danych.
