from app.analytics.trend import derive_multi_trend
from app.analytics.momentum import classify_force
from app.analytics.volatility import estimate_volatility
from app.analytics.correlation import safe_corr
from app.analytics.scoring import score_from_quotes, classify_score
from app.alerts.rules import generate_alerts
from app.config import HISTORY_LIMIT


def _update_history(history, quote):
    symbol = quote["symbol"]
    history.setdefault(symbol, [])
    history[symbol].append({
        "price": quote["price"],
        "change_percent": quote["change_percent"],
        "direction": quote["direction"]
    })
    history[symbol] = history[symbol][-HISTORY_LIMIT:]


def build_macro_snapshot(quotes, history):
    asset_map = {q["symbol"]: q for q in quotes}

    for q in quotes:
        _update_history(history, q)

    xau_hist = [p["change_percent"] for p in history.get("XAUUSD", [])][-20:]
    assets = []

    for q in quotes:
        trends = derive_multi_trend(q["change_percent"])
        vol = estimate_volatility(history.get(q["symbol"], []))
        own_hist = [p["change_percent"] for p in history.get(q["symbol"], [])][-20:]
        corr = safe_corr(own_hist, xau_hist) if q["symbol"] != "XAUUSD" else 1.0

        if trends["short"] == "alta" and trends["medium"] == "alta":
            classification = "bullish continuation"
        elif trends["short"] == "baixa" and trends["medium"] == "baixa":
            classification = "bearish continuation"
        elif trends["short"] == "alta" and trends["medium"] == "baixa":
            classification = "bullish reversal"
        elif trends["short"] == "baixa" and trends["medium"] == "alta":
            classification = "bearish reversal"
        else:
            classification = "neutral / indecisão"

        assets.append({
            "symbol": q["symbol"],
            "display_name": q["display_name"],
            "price": q["price"],
            "change_percent": q["change_percent"],
            "intraday_move": q["change_percent"],
            "direction": q["direction"],
            "force": classify_force(q["change_percent"]),
            "recent_volatility": vol,
            "correlation_with_xauusd": corr,
            "trend_short": trends["short"],
            "trend_medium": trends["medium"],
            "trend_long": trends["long"],
            "classification": classification
        })

    macro_score = score_from_quotes(asset_map)
    regime = classify_score(macro_score)
    alerts = generate_alerts(asset_map, macro_score)

    xau_bias = "neutro"
    if macro_score >= 60:
        xau_bias = "confirmação compradora no ouro"
    elif macro_score <= 40:
        xau_bias = "pressão baixista no ouro"

    return {
        "macro_score": macro_score,
        "regime": regime,
        "xau_bias": xau_bias,
        "assets": assets,
        "alerts": alerts,
        "updated_at": ""
    }