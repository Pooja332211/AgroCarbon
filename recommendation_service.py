"""Smart agronomic recommendation service."""


def recommendations(data: dict, n_loss: float, total_loss: float) -> list:
    rec = []

    soc = float(data.get("Soil_Organic_Carbon", 1.5))
    ph = float(data.get("Soil_pH", 6.5))
    app_rate = float(data.get("Application_Rate", 150))
    water = float(data.get("Water_Amount", 300))
    bd = float(data.get("Bulk_Density", 1.3))

    if soc < 1.0:
        rec.append("🌾 Add organic compost to improve soil organic carbon (target >2%)")
    elif soc < 1.5:
        rec.append("🌿 Consider green manure crops to gradually increase SOC")

    if app_rate > 300:
        rec.append("⚠️ Reduce fertilizer application rate — current level risks runoff and leaching")
    elif app_rate > 200:
        rec.append("📉 Consider split-application strategy to reduce fertilizer loss")

    if ph < 5.5:
        rec.append("🪨 Apply agricultural lime to correct soil acidity (target pH 6.0–7.0)")
    elif ph < 6.0:
        rec.append("🪨 Light lime application recommended — soil is slightly acidic")
    elif ph > 7.5:
        rec.append("🌱 Apply sulfur or acidifying fertilizer to lower soil pH")

    if n_loss > 40:
        rec.append("🧪 Switch to slow-release or coated fertilizers to reduce nitrogen loss")
    elif n_loss > 25:
        rec.append("🧪 Use nitrification inhibitors to reduce N volatilization")

    if water > 500:
        rec.append("💧 Reduce irrigation — excess water accelerates nutrient leaching")
    elif water < 100:
        rec.append("💧 Increase irrigation frequency for optimal nutrient uptake")

    if bd > 1.5:
        rec.append("🚜 Deep tillage recommended — high bulk density restricts root growth")

    if total_loss > 50:
        rec.append("🌍 High fertilizer loss detected — consider precision agriculture techniques")

    if not rec:
        rec.append("✅ Soil and fertilizer management looks good! Maintain current practices.")

    return rec
