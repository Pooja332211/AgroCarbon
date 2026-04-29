"""Input validation service."""


VALID_RANGES = {
    "Soil_pH": (3.0, 10.0),
    "Soil_Organic_Carbon": (0.1, 10.0),
    "Total_Nitrogen": (10, 1000),
    "Available_Phosphorus": (1, 200),
    "Available_Potassium": (10, 1000),
    "Bulk_Density": (0.5, 2.5),
    "Application_Rate": (10, 600),
    "Water_Amount": (10, 2000),
    "Rainfall": (0, 500),
    "Temperature": (-10, 60),
}


def validate(data: dict) -> tuple:
    """
    Validate input data. Returns (is_valid, error_message).
    """
    for field, (min_val, max_val) in VALID_RANGES.items():
        val = data.get(field)
        if val is None:
            continue  # Missing optional fields are defaulted elsewhere
        try:
            val = float(val)
        except (TypeError, ValueError):
            return False, f"Field '{field}' must be a number"
        if val < min_val or val > max_val:
            return False, f"Field '{field}' must be between {min_val} and {max_val} (got {val})"

    if data.get("Application_Rate", 0) > 500:
        return False, "Application rate too high (max 500 kg/ha)"

    return True, None
