def classify_trend(value: float) -> str:
    if value > 0.35:
        return "alta"
    if value < -0.35:
        return "baixa"
    return "lateral"


def derive_multi_trend(change_percent: float):
    short_val = change_percent
    medium_val = change_percent * 0.65
    long_val = change_percent * 0.35
    return {
        "short": classify_trend(short_val),
        "medium": classify_trend(medium_val),
        "long": classify_trend(long_val),
    }