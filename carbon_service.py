"""Carbon emission calculation service."""


def calculate_carbon(n_loss: float):
    """
    Estimate CO2-equivalent emissions from nitrogen loss.
    N2O emission factor: 1% of N loss → N2O → * 44/28 → CO2-eq * 298
    Simplified formula used here.
    """
    # N2O from nitrogen loss (IPCC Tier 1: 1% of applied N lost as N2O)
    n2o_n = n_loss * 0.01  # kg N as N2O-N per ha
    n2o = n2o_n * (44 / 28)  # convert N to N2O
    co2_eq = n2o * 298  # GWP of N2O

    # Add direct CO2 from organic matter decomposition
    carbon = round(co2_eq + (n_loss * 0.15), 2)

    if carbon < 30:
        risk = "Low"
    elif carbon < 60:
        risk = "Medium"
    elif carbon < 100:
        risk = "High"
    else:
        risk = "Critical"

    return carbon, risk
