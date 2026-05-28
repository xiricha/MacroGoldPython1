from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DB_PATH = BASE_DIR / "storage" / "sqlite.db"

CDP_URL = "http://127.0.0.1:9222"
TARGET_URL_KEYWORD = "investing.com"
TARGET_URL_SECONDARY = "portfolio"
UPDATE_INTERVAL_SECONDS = 1

TRACKED_ASSETS = {
    "XAU/USD": "XAUUSD",
    "XAU/Dólar": "XAUUSD",
    "Ouro": "XAUUSD",
    "Índice Dólar": "DXY",
    "Indice Dólar": "DXY",
    "DXY": "DXY",
    "S&P 500 VIX": "VIX",
    "S&P 500 VIX Futuros": "VIX_FUT",
    "EUA a 10 anos": "US10Y",
    "US 10Y": "US10Y",
    "Bloomberg Commodity": "BCOM",
    "Prata": "SILVER",
    "Cobre": "COPPER",
    "Platina": "PLATINUM",
}

PRIORITY_MACRO = [
    "XAUUSD",
    "DXY",
    "VIX",
    "US10Y",
    "BCOM",
    "SILVER",
    "COPPER",
    "PLATINUM",
]

ALERT_MIN_SCORE_HIGH = 75
ALERT_MIN_SCORE_LOW = 25
HISTORY_LIMIT = 300