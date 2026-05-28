from statistics import pstdev


def estimate_volatility(history_points):
    if len(history_points) < 2:
        return 0.0

    values = [p["change_percent"] for p in history_points[-20:]]
    if len(values) < 2:
        return 0.0

    return round(pstdev(values), 4)