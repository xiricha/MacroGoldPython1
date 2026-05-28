def clamp(value, min_v=0, max_v=100):
    return max(min_v, min(max_v, value))


def score_from_quotes(asset_map):
    score = 50.0

    xau = asset_map.get("XAUUSD")
    dxy = asset_map.get("DXY")
    vix = asset_map.get("VIX")
    us10y = asset_map.get("US10Y")
    bcom = asset_map.get("BCOM")
    silver = asset_map.get("SILVER")
    copper = asset_map.get("COPPER")
    platinum = asset_map.get("PLATINUM")

    if xau:
        score += xau["change_percent"] * 8
    if dxy:
        score -= dxy["change_percent"] * 7
    if us10y:
        score -= us10y["change_percent"] * 6
    if vix:
        score -= vix["change_percent"] * 2
    if bcom:
        score += bcom["change_percent"] * 4
    if silver:
        score += silver["change_percent"] * 3
    if copper:
        score += copper["change_percent"] * 2
    if platinum:
        score += platinum["change_percent"] * 2

    return round(clamp(score), 2)


def classify_score(score):
    if score <= 20:
        return "forte venda"
    if score <= 40:
        return "pressão vendedora"
    if score <= 60:
        return "neutro"
    if score <= 80:
        return "pressão compradora"
    return "forte compra"