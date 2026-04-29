"""Carbon credit calculation service."""


def calculate_credits(carbon_emission: float, area_ha: float = 1.0) -> dict:
    """
    Calculate carbon credits based on emission reduction potential.
    Baseline: 80 kg CO2-eq/ha average for the region.
    Each tonne CO2-eq reduced = 1 carbon credit.
    """
    baseline_kg_per_ha = 80.0
    actual_per_ha = carbon_emission / max(area_ha, 0.1)

    reduction_kg = max(0, baseline_kg_per_ha - actual_per_ha)
    reduction_tonnes = reduction_kg / 1000.0
    credits = round(reduction_tonnes * area_ha, 4)

    # Carbon market price (indicative, USD per tonne CO2-eq)
    price_per_credit = 15.0
    estimated_value_usd = round(credits * price_per_credit, 2)

    return {
        "credits": credits,
        "reduction_kg_co2": round(reduction_kg * area_ha, 2),
        "estimated_value_usd": estimated_value_usd,
    }
