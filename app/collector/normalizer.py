from app.config import TRACKED_ASSETS


def parse_number_br(value: str) -> float:
    if value is None:
        return 0.0
    value = value.strip().replace("%", "")
    value = value.replace(".", "").replace(",", ".")
    value = value.replace("−", "-").replace("–", "-")
    try:
        return float(value)
    except Exception:
        return 0.0


def normalize_asset_name(name: str) -> str:
    cleaned = (name or "").strip()
    if cleaned in TRACKED_ASSETS:
        return TRACKED_ASSETS[cleaned]
    return cleaned.upper().replace(" ", "_")


def normalize_quote(display_name: str, price_text: str, change_text: str, timestamp_text: str):
    symbol = normalize_asset_name(display_name)
    change_percent = parse_number_br(change_text)
    price = parse_number_br(price_text)
    direction = "alta" if change_percent > 0 else "baixa" if change_percent < 0 else "neutro"

    return {
        "symbol": symbol,
        "display_name": display_name,
        "price": price,
        "price_text": price_text,
        "change_percent": change_percent,
        "change_percent_text": change_text,
        "direction": direction,
        "timestamp_text": timestamp_text,
    }