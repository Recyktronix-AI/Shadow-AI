#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HADES (ShadowMining) — demo filaru 6 systemu Shadow.

Uruchomienie:  python demo.py            (raport dobowy)
               python demo.py --tydzien  (raport tygodniowy)

Zero zależności zewnętrznych. Dane w 100% symulacyjne (12 wirtualnych
workerów). Po podłączeniu prawdziwych koparek źródło danych podmieniamy
na API poola + kolektor lokalny — architektura agentów zostaje bez zmian.
"""

import argparse
import random
import sys
from dataclasses import dataclass


# --------------------------- dane symulacyjne ---------------------------

MODELE = [
    ("Antminer S19j Pro", 100.0),
    ("Antminer S19 XP", 140.0),
    ("Whatsminer M30S++", 112.0),
    ("Antminer L7", 9500.0),   # Scrypt, inna skala
    ("Whatsminer M50", 126.0),
    ("Antminer S21", 200.0),
]

MONETY = [
    ("BTC", 0.000042, 350000.0),   # (ticker, nagroda/h na workera, kurs PLN)
    ("LTC", 0.0009, 420.0),
    ("KAS", 1.4, 0.45),
]

ENERGIA_PLN_KWH = 0.62
POOL_FEE = 0.02        # 2% opłaty poola


@dataclass
class Worker:
    nr: int
    model: str
    hashrate_decl: float          # TH/s wg specyfikacji
    hashrate: float = 0.0         # TH/s realne
    temp: float = 0.0             # °C
    fan: int = 0                  # %
    moc: float = 0.0              # W
    uptime_h: float = 0.0
    rejected: int = 0
    stale: int = 0
    moneta: str = "BTC"

    def seria(self, rng: random.Random) -> None:
        self.hashrate = self.hashrate_decl * rng.uniform(0.86, 1.02)
        self.temp = rng.uniform(55, 88)
        self.fan = rng.randint(60, 100)
        self.moc = self.hashrate_decl * rng.uniform(28, 36)
        self.uptime_h += rng.uniform(0.5, 2.0)
        self.rejected += rng.randint(0, 3)
        self.stale += rng.randint(0, 2)


def buduj_flote(rng: random.Random) -> list:
    return [Worker(i + 1, *rng.choice(MODELE), moneta=rng.choice(MONETY)[0])
            for i in range(12)]


# ------------------------------ persony --------------------------------

class Cerber:
    """MinerMonitor — strażnik urządzeń."""

    def raport(self, workers: list) -> dict:
        dane = [{"nr": w.nr, "model": w.model, "temp": round(w.temp, 1),
                 "fan": w.fan, "moc_W": round(w.moc),
                 "uptime_h": round(w.uptime_h, 1)} for w in workers]
        najgorzej = max(workers, key=lambda w: w.temp)
        return {"temperatura_max": round(najgorzej.temp, 1),
                "najgorzej": najgorzej.nr,
                "moc_calkowita_W": sum(w.moc for w in workers),
                "pracuja": dane}


class Minos:
    """HashrateAnalytics — ocena i analiza mocy."""

    def raport(self, workers: list) -> dict:
        th = sum(w.hashrate for w in workers)
        dekl = sum(w.hashrate_decl for w in workers)
        eff = th / dekl * 100 if dekl else 0
        odrzucone = sum(w.rejected for w in workers)
        stare = sum(w.stale for w in workers)
        slabi = [w.nr for w in workers if w.hashrate / w.hashrate_decl < 0.9]
        return {"hashrate_THs": round(th, 1),
                "deklarowane_THs": round(dekl, 1),
                "sprawnosc_proc": round(eff, 1),
                "rejected": odrzucone, "stale": stare,
                "slabe_workery": slabi}


class Chronos:
    """CoinTracker — monety i przepływy (saldo symulacyjne)."""

    def raport(self, workers: list, godziny: float, rng: random.Random) -> dict:
        salda = {}
        for ticker, nagroda, _kurs in MONETY:
            n = sum(1 for w in workers if w.moneta == ticker)
            if n:
                salda[ticker] = round(n * nagroda * godziny * rng.uniform(0.95, 1.05), 6)
        return {"saldo_sym": salda,
                "kursy_PLN": {t: k for t, _n, k in MONETY},
                "ostatnia_wyplata": "2026-12-12 (demo)"}


class Pluton:
    """ProfitCalculator — bogactwo: przychód minus energia minus pool."""

    def raport(self, workers: list, godziny: float, rng: random.Random) -> dict:
        przychod = 0.0
        for w in workers:
            for ticker, nagroda, kurs in MONETY:
                if w.moneta == ticker:
                    przychod += nagroda * w.hashrate / max(w.hashrate_decl, 0.1) * godziny * kurs
        przychod *= rng.uniform(0.95, 1.05)
        energia = sum(w.moc for w in workers) / 1000 * godziny * ENERGIA_PLN_KWH
        oplata = przychod * POOL_FEE
        zysk = przychod - energia - oplata
        return {"przychod_PLN": round(przychod, 2),
                "energia_PLN": round(energia, 2),
                "oplata_pool_PLN": round(oplata, 2),
                "zysk_PLN": round(zysk, 2)}


class Erynie:
    """AlertMaster — progi temperatury i spadku hashrate."""

    TEMP_MAX = 85.0
    EFF_MIN = 90.0

    def raport(self, workers: list, minos: dict) -> list:
        alerty = []
        for w in workers:
            if w.temp >= self.TEMP_MAX:
                alerty.append("[TEMP] Worker %d (%s): %.1f C >= %.0f C"
                              % (w.nr, w.model, w.temp, self.TEMP_MAX))
        if minos["sprawnosc_proc"] < self.EFF_MIN:
            alerty.append("[HASH] Sprawnosc floty %s%% < %s%%"
                          % (minos["sprawnosc_proc"], self.EFF_MIN))
        for nr in minos["slabe_workery"][:3]:
            alerty.append("[HASH] Worker %d traci moc vs deklaracja" % nr)
        return alerty or ["brak alertow — flota stabilna"]


class Lethes:
    """ReportMaster — archiwizacja i raporty (dzien / tydzien / miesiac)."""

    def raport(self, cerber: dict, minos: dict, chronos: dict,
               pluton: dict, erynie: list) -> str:
        linia = "=" * 62
        linie = [
            linia,
            "HADES (ShadowMining) — RAPORT DEMO (dane symulacyjne)",
            linia,
            "",
            "CERBER  — device guard",
            "  temp max: %s C (worker %s)" % (cerber["temperatura_max"], cerber["najgorzej"]),
            "  moc calkowita: %.1f kW" % (cerber["moc_calkowita_W"] / 1000),
            "",
            "MINOS   — hashrate",
            "  %s / %s TH/s  (%s%%)" % (minos["hashrate_THs"],
                                        minos["deklarowane_THs"],
                                        minos["sprawnosc_proc"]),
            "  rejected: %s   stale: %s" % (minos["rejected"], minos["stale"]),
            "",
            "CHRONOS — monety (saldo symulacyjne)",
        ]
        for t, s in chronos["saldo_sym"].items():
            linie.append("  %s: %s" % (t, s))
        linie += [
            "",
            "PLUTON  — kalkulacja bogactwa",
            "  przychod: %s PLN   energia: %s PLN" % (pluton["przychod_PLN"],
                                                       pluton["energia_PLN"]),
            "  pool (%d%%): %s PLN" % (int(POOL_FEE * 100), pluton["oplata_pool_PLN"]),
            "  ZYSK: %s PLN" % pluton["zysk_PLN"],
            "",
            "ERYNIE  — alerty",
        ]
        for a in erynie:
            linie.append("  %s" % a)
        linie += [
            "",
            "LETHES  — archiwizacja: raport zapisany w historii sesji (demo)",
            linia,
        ]
        return chr(10).join(linie)


# ------------------------------- runner --------------------------------

AGENTY = {"cerber": Cerber, "minos": Minos, "chronos": Chronos,
          "pluton": Pluton, "erynie": Erynie, "lethes": Lethes}


def main() -> int:
    parser = argparse.ArgumentParser(description="HADES demo (ShadowMining)")
    parser.add_argument("--tydzien", action="store_true", help="horizont tygodniowy")
    parser.add_argument("--seed", type=int, default=None, help="powtarzalna symulacja")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    godziny = 168.0 if args.tydzien else 24.0

    workers = buduj_flote(rng)
    for w in workers:
        w.seria(rng)

    cerber = Cerber().raport(workers)
    minos = Minos().raport(workers)
    chronos = Chronos().raport(workers, godziny, rng)
    pluton = Pluton().raport(workers, godziny, rng)
    erynie = Erynie().raport(workers, minos)
    print(Lethes().raport(cerber, minos, chronos, pluton, erynie))
    print("")
    print("Horizont: %.0f h   Workery: %d   (DEMO — dane symulacyjne)"
          % (godziny, len(workers)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
