def classify_force(change_percent: float) -> str:
    abs_value = abs(change_percent)
    if abs_value >= 1.5:
        return "muito forte"
    if abs_value >= 0.8:
        return "forte"
    if abs_value >= 0.3:
        return "moderada"
    return "fraca"