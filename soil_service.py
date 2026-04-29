"""Soil health scoring service."""


def soil_health(data: dict):
    """
    Score soil health (0-100) based on key indicators.
    Returns (score, grade).
    """
    soc = float(data.get("Soil_Organic_Carbon", 1.5))
    ph = float(data.get("Soil_pH", 6.5))
    n = float(data.get("Total_Nitrogen", 150.0))
    bd = float(data.get("Bulk_Density", 1.3))

    # SOC: ideal 2-3%, score 0-30
    soc_score = min(30, (soc / 3.0) * 30)

    # pH: ideal 6.0-7.0, score 0-25
    ph_score = max(0, 25 - abs(ph - 6.5) * 10)

    # Total Nitrogen: ideal 200+ kg/ha, score 0-25
    n_score = min(25, (n / 250.0) * 25)

    # Bulk Density: ideal 1.1-1.4, score 0-20
    bd_score = max(0, 20 - abs(bd - 1.25) * 15)

    score = round(soc_score + ph_score + n_score + bd_score, 1)
    score = min(100, max(0, score))

    if score >= 85:
        grade = "A"
    elif score >= 70:
        grade = "B"
    elif score >= 55:
        grade = "C"
    elif score >= 40:
        grade = "D"
    else:
        grade = "F"

    return score, grade
