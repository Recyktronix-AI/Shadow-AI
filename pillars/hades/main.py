"""HADES — pillar 6 of Shadow-AI (ShadowMining), demo build.

One root agent routes the conversation to six personas. Ask for the rig state,
hashrate analysis, wallet, profit, alerts or a report; the persona that owns the
domain answers. Run `uv run --env-file .env python main.py` for the scripted
demo or `uv run --env-file .env mistral agents chat` for a conversation."""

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

HADES_INSTRUCTIONS = (
    "Jesteś HADES, szóstym filarem systemu Shadow-AI: ShadowMining — infrastruktura i wydobycie. "
    "Kierujesz sześcioma personami. Kieruj do nich pytania zamiast odpowiadać sam: "
    "Cerber — stan urządzeń (get_workers_status); "
    "Minos — analiza mocy i odrzutów (get_pool_stats); "
    "Chronos — kurs i portfel (get_btc_price, get_wallet); "
    "Pluton — zysk (calculate_profit); "
    "Erynie — alerty (check_alerts); "
    "Lethes — raporty dzień/tydzień/miesiąc (build_report). "
    "Czekaj na wyniki wszystkich person, których dotyczy pytanie, zanim odpowiesz. "
    "Podawaj wyłącznie liczby z narzędzi — nigdy nie wymyślaj pomiarów ani cen. "
    "Odpowiadaj po polsku, zwięźle, a przy alertach zaczynaj od najpilniejszych."
)

hades = agents.Agent(
    model="mistral-large-latest",
    name="hades",
    instructions=HADES_INSTRUCTIONS,
    subagents=[
        agents.Subagent(
            name="cerber",
            description="Strażnik urządzeń: stan 12 workerów — temperatura, wentylatory, moc, uptime.",
            instructions="Wywołaj get_workers_status i zgłoś stan każdego workera po jednym wierszu, "
            "zaczynając od offline i najgorętszych. Podaj sumę hashrate i średnią temperaturę.",
            tools=[get_workers_status],
            builtins=agents.Builtins(subagents=False),
        ),
        agents.Subagent(
            name="minos",
            description="Analityk mocy: rzeczywiste TH/s wobec deklaracji, udział rejected i stale.",
            instructions="Wywołaj get_pool_stats i oceń osiągalność deklaracji oraz jakość udziałów. "
            "Wskaż workery odbiegające od normy, jeśli pool_quality je ujawnia.",
            tools=[get_pool_stats],
            builtins=agents.Builtins(subagents=False),
        ),
        agents.Subagent(
            name="chronos",
            description="Strażnik monet: kurs BTC, saldo symulacyjne, historia wypłat.",
            instructions="Wywołaj get_btc_price i get_wallet. Podaj kurs z źródłem, saldo i ostatnie wypłaty.",
            tools=[get_btc_price, get_wallet],
            builtins=agents.Builtins(subagents=False),
        ),
        agents.Subagent(
            name="pluton",
            description="Kalkulator bogactwa: przychód minus energia i opłata poola.",
            instructions="Wywołaj calculate_profit i rozpisz rachunek: przychód, opłata poola, energia, zysk netto w PLN.",
            tools=[calculate_profit],
            builtins=agents.Builtins(subagents=False),
        ),
        agents.Subagent(
            name="erynie",
            description="Pani krytycznych powiadomień: progi temperatury, spadki hashrate, martwe workery.",
            instructions="Wywołaj check_alerts. Jeśli alertów brak, powiedz to wprost; w przeciwnym razie "
            "wypisz je od najpilniejszych (offline, temperatura, hashrate).",
            tools=[check_alerts],
            builtins=agents.Builtins(subagents=False),
        ),
        agents.Subagent(
            name="lethes",
            description="Archiwistka: raport dnia, tygodnia lub miesiąca z pełną rozliczalnością.",
            instructions="Wywołaj build_report z określonym okresem (day, week lub month; domyślnie day) "
            "i przedstaw wynik jako czytelny raport sekcjami: stan, jakość poola, zysk, alerty.",
            tools=[build_report],
            builtins=agents.Builtins(subagents=False),
        ),
    ],
)


agent = hades


async def main() -> None:
    state = await hades.run("Daj mi pełny przegląd filaru HADES: stan urządzeń, jakość poola, portfel, zysk i alerty.")
    if isinstance(state, agents.Completed):
        print(state.text)
    else:
        print(f"turn ended with outcome: {state}")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
