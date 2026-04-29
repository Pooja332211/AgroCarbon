import logging
import joblib
import numpy as np
import pandas as pd
import os

logger = logging.getLogger("agrocarbon.ml")

BASE_DIR = os.path.dirname(__file__)

_models = None
_encoders = None
_load_error = None


def load_models():
    global _models, _encoders, _load_error

    if _load_error:
        raise RuntimeError(f"Model loading previously failed: {_load_error}")

    if _models is None:
        logger.info("🔄 Loading ML models...")
        model_path = os.path.join(BASE_DIR, "models_v2.pkl")
        enc_path = os.path.join(BASE_DIR, "encoders_v2.pkl")

        try:
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Model file not found: {model_path}")
            if not os.path.exists(enc_path):
                raise FileNotFoundError(f"Encoders file not found: {enc_path}")

            _models = joblib.load(model_path)
            _encoders = joblib.load(enc_path)
            logger.info("✅ ML models loaded successfully")
        except Exception as e:
            _load_error = str(e)
            logger.error(f"❌ Model load error: {e}")
            raise

    return _models, _encoders


def encode_category(encoders: dict, col: str, value: str):
    """Safely encode a categorical value, fallback to 0 if unseen."""
    le = encoders.get(col)
    if le is None:
        return 0
    try:
        return int(le.transform([value])[0])
    except (ValueError, KeyError):
        # Unseen label — use first class as fallback
        logger.warning(f"Unknown label '{value}' for '{col}', using default")
        return 0


def predict_losses(data: dict) -> dict:
    """
    Run prediction using the ML model.
    Falls back to a physics-based formula if model unavailable.
    """
    try:
        models, encoders = load_models()
        feature_cols = models["features"]

        row = {
            "Soil_pH": float(data.get("Soil_pH", 6.5)),
            "Soil_Organic_Carbon": float(data.get("Soil_Organic_Carbon", 1.5)),
            "Total_Nitrogen": float(data.get("Total_Nitrogen", 150.0)),
            "Available_Phosphorus": float(data.get("Available_Phosphorus", 20.0)),
            "Available_Potassium": float(data.get("Available_Potassium", 200.0)),
            "Bulk_Density": float(data.get("Bulk_Density", 1.3)),
            "Rainfall": float(data.get("Rainfall", 50.0)),
            "Temperature": float(data.get("Temperature", 25.0)),
            "Application_Rate": float(data.get("Application_Rate", 150.0)),
            "Water_Amount": float(data.get("Water_Amount", 300.0)),
            "Crop_Type": encode_category(encoders, "Crop_Type", data.get("Crop_Type", "Rice")),
            "Soil_Type": encode_category(encoders, "Soil_Type", data.get("Soil_Type", "Loamy")),
            "Fertilizer_Type": encode_category(encoders, "Fertilizer_Type", data.get("Fertilizer_Type", "Urea")),
            "Application_Method": encode_category(encoders, "Application_Method", data.get("Application_Method", "Broadcast")),
        }

        # Only use columns the model was trained on
        df_input = pd.DataFrame([row])
        # Fill any missing expected columns with 0
        for col in feature_cols:
            if col not in df_input.columns:
                df_input[col] = 0
        df_input = df_input[feature_cols]

        total_loss = float(models["total"].predict(df_input)[0])
        n_loss = float(models["nitrogen"].predict(df_input)[0])

        return {
            "total_loss": round(max(0, total_loss), 2),
            "nitrogen_loss": round(max(0, n_loss), 2),
            "source": "ml_model"
        }

    except Exception as e:
        logger.warning(f"ML model unavailable ({e}), using formula fallback")
        return _formula_fallback(data)


def _formula_fallback(data: dict) -> dict:
    """
    Physics-based fallback when ML model is not available.
    """
    app_rate = float(data.get("Application_Rate", 150.0))
    water = float(data.get("Water_Amount", 300.0))
    ph = float(data.get("Soil_pH", 6.5))
    soc = float(data.get("Soil_Organic_Carbon", 1.5))
    rainfall = float(data.get("Rainfall", 20.0))

    # Higher water/rainfall = more leaching loss
    leach_factor = min(0.4, (water + rainfall) / 2000)
    # Lower SOC = less nitrogen retention
    retention = min(0.3, soc / 10.0)
    # pH deviation from optimal (6.5)
    ph_factor = abs(ph - 6.5) / 10.0

    total_loss = app_rate * (0.15 + leach_factor + ph_factor - retention)
    total_loss = max(5.0, min(total_loss, app_rate * 0.6))

    n_fraction = 0.25  # Typical N content in mixed fertilizer
    n_loss = total_loss * n_fraction

    return {
        "total_loss": round(total_loss, 2),
        "nitrogen_loss": round(n_loss, 2),
        "source": "formula_fallback"
    }


def get_encoder_classes():
    """Return valid classes for each categorical column."""
    try:
        _, encoders = load_models()
        return {col: list(le.classes_) for col, le in encoders.items()}
    except Exception:
        return {
            "Crop_Type": ["Citrus", "Corn", "Rice", "Vegetable", "Wheat"],
            "Soil_Type": ["Clay", "Loamy", "Sandy", "Silty"],
            "Fertilizer_Type": ["Ammonium Sulfate", "DAP", "NPK", "Urea"],
            "Application_Method": ["Broadcast", "Drip", "Fertigation", "Side Dressing"]
        }
