# Shadow-AI

System agentów AI podzielony na filary. Każdy filar to domena życiowa z własnymi personami.

## Filary

| Filar | Domena | Status |
| --- | --- | --- |
| AGORA | Handel i operacje — marże, wyceny, rynek, sprzedaż (Hugo, Oskar, Milo, Vega, Rita, Nadia, Bruno) | planowany |
| AREOPAG | Prawo i formalności — umowy, RODO, urząd (Mecenas Lex, Cytryn) | planowany |
| MOUSEION | Wiedza i media — research, analizy, nauka (Nox, Iris, Lina, Channel) | planowany |
| OIKOS | Dom i życie — trening, podróże, smart home (Jaro, Sena, Nina, Marco, Atlas) | planowany |
| KENTRON | Centrum dowodzenia — system, status, decyzje (Vera, Beza, Leo, Shadow) | planowany |
| HADES | ShadowMining — infrastruktura i wydobycie (Cerber, Minos, Chronos, Pluton, Erynie, Lethes) | **demo w `pillars/hades/`** |

## HADES (ShadowMining) — filar 6

Demo działające na danych symulacyjnych (12 wirtualnych workerów):

1. **Cerber** (MinerMonitor) — strażnik urządzeń: temperatura, wentylatory, moc, uptime
2. **Minos** (HashrateAnalytics) — ocena i analiza mocy: TH/s vs deklaracja, rejected/stale
3. **Chronos** (CoinTracker) — śledzenie monet i przepływów: saldo symulacyjne, kurs, wypłaty
4. **Pluton** (ProfitCalculator) — kalkulacja bogactwa: przychód − energia − opłata poola
5. **Erynie** (AlertMaster) — krytyczne powiadomienia: progi temperatury i spadku hashrate
6. **Lethes** (ReportMaster) — archiwizacja i raporty: dzień / tydzień / miesiąc

Demo uruchamiasz na żądanie (bez harmonogramu, bez Slacka). Po zakupie koparek źródło
danych podmieniamy na API poola i kolektor lokalny — architektura pozostaje bez zmian.

Instrukcja uruchomienia: [pillars/hades/README.md](pillars/hades/README.md).
