from datetime import datetime


def build_alert(level, title, technical_reason, interpretation, visual_confirmation, symbol=None):
    return {
        "level": level,
        "title": title,
        "technical_reason": technical_reason,
        "interpretation": interpretation,
        "visual_confirmation": visual_confirmation,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "symbol": symbol
    }