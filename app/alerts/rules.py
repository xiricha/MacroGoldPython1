from app.alerts.templates import build_alert
from app.config import ALERT_MIN_SCORE_HIGH, ALERT_MIN_SCORE_LOW


def generate_alerts(asset_map, macro_score):
    alerts = []

    xau = asset_map.get("XAUUSD")
    dxy = asset_map.get("DXY")
    vix = asset_map.get("VIX")
    us10y = asset_map.get("US10Y")
    silver = asset_map.get("SILVER")
    copper = asset_map.get("COPPER")
    bcom = asset_map.get("BCOM")

    if xau and dxy and xau["change_percent"] > 0.3 and dxy["change_percent"] < -0.2:
        alerts.append(build_alert(
            "alto",
            "DXY em queda confirmando pressão compradora no ouro",
            "XAUUSD em alta com DXY em movimento inverso relevante.",
            "Fluxo clássico de suporte para compra em ouro.",
            "xau_up + dxy_down",
            "XAUUSD"
        ))

    if us10y and us10y["change_percent"] > 0.25:
        alerts.append(build_alert(
            "médio",
            "US10Y subindo com força",
            "Yield de 10 anos em alta pressiona valuation do ouro.",
            "Monitorar enfraquecimento comprador ou reversão baixista em XAUUSD.",
            "us10y_up",
            "US10Y"
        ))

    if silver and copper and bcom:
        if silver["change_percent"] > 0 and copper["change_percent"] > 0 and bcom["change_percent"] > 0:
            alerts.append(build_alert(
                "alto",
                "Metais e commodities confirmando expansão",
                "Prata, cobre e índice de commodities alinhados na mesma direção.",
                "Confirmação macro positiva para força compradora em ouro.",
                "metals_alignment",
                "BCOM"
            ))

    if vix and vix["change_percent"] < -0.3:
        alerts.append(build_alert(
            "médio",
            "VIX em queda",
            "Redução de aversão ao risco no curto prazo.",
            "Pode favorecer ambiente de fluxo pró-risco; interpretar junto com DXY e yields.",
            "vix_down",
            "VIX"
        ))

    if macro_score >= ALERT_MIN_SCORE_HIGH:
        alerts.append(build_alert(
            "crítico",
            "CONFIRMAÇÃO DE FORÇA COMPRADORA NO OURO",
            "Score macro em faixa superior com alinhamento agregado favorável.",
            "Cenário favorece continuidade altista, salvo divergências locais no preço.",
            "macro_score_high",
            "XAUUSD"
        ))

    if macro_score <= ALERT_MIN_SCORE_LOW:
        alerts.append(build_alert(
            "crítico",
            "ALERTA DE POSSÍVEL REVERSÃO NO OURO",
            "Score macro em faixa de forte pressão vendedora.",
            "Cenário pede cautela com compras e observação de reversão baixista.",
            "macro_score_low",
            "XAUUSD"
        ))

    return alerts