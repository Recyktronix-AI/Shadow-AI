"""Demo configuration of the HADES pillar. Every number here is a placeholder
for the real rig: swap this module when real miners and a pool arrive."""

WORKER_COUNT = 12
TICK_SECONDS = 900
DECLARED_HASHRATE_THS = 100.0
DECLARED_POWER_W = 3000.0

ENERGY_PRICE_PLN_PER_KWH = 1.20
POOL_FEE_FRACTION = 0.02
USD_PLN_RATE = 4.00

TEMP_ALERT_C = 85.0
HASHRATE_DROP_ALERT_FRACTION = 0.20
MIN_FAN_PCT = 60.0

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
FALLBACK_BTC_USD = 95000.0

START_BALANCE_BTC = 0.00500
EARN_RATE_BTC_PER_DAY = 0.00042

PERIOD_HOURS = {"day": 24, "week": 168, "month": 720}
