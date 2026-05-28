def safe_corr(series_a, series_b):
    if len(series_a) < 3 or len(series_b) < 3 or len(series_a) != len(series_b):
        return 0.0

    avg_a = sum(series_a) / len(series_a)
    avg_b = sum(series_b) / len(series_b)

    num = sum((a - avg_a) * (b - avg_b) for a, b in zip(series_a, series_b))
    den_a = sum((a - avg_a) ** 2 for a in series_a) ** 0.5
    den_b = sum((b - avg_b) ** 2 for b in series_b) ** 0.5

    if den_a == 0 or den_b == 0:
        return 0.0

    return round(num / (den_a * den_b), 4)