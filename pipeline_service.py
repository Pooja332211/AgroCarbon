"""Main prediction pipeline — orchestrates ML, weather, and all services."""
import logging
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ml.model_loader import predict_losses
from db import get_connection
from services.carbon_service import calculate_carbon
from services.soil_service import soil_health
from services.recommendation_service import recommendations
from services.validation_service import validate
from services.weather_service import get_weather
from services.credit_service import calculate_credits

logger = logging.getLogger("agrocarbon.pipeline")


def get_user_id_by_username(username: str):
    if not username:
        return None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        return row["id"] if row else None
    except Exception as e:
        logger.warning(f"Could not look up user_id: {e}")
        return None


def save_record(user_id, farmer: str, location: str, result: dict):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO farmer_records
          (user_id, farmer_name, location, crop_type, soil_type,
           total_loss, nitrogen_loss, carbon_emission, carbon_risk,
           soil_score, soil_grade, carbon_credits, recommendations)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            user_id,
            farmer,
            location,
            result.get("crop_type", ""),
            result.get("soil_type", ""),
            result["fertilizer"]["total_loss"],
            result["fertilizer"]["nitrogen_loss"],
            result["carbon"]["value"],
            result["carbon"]["risk"],
            result["soil"]["score"],
            result["soil"]["grade"],
            result["credits"]["credits"],
            json.dumps(result["recommendations"]),
        ))
        conn.commit()
        conn.close()
        logger.info(f"Record saved for user_id={user_id}")
    except Exception as e:
        logger.error(f"DB save error: {e}")


def run_prediction(data: dict, username: str = None) -> dict:
    logger.info(f"Pipeline started | keys: {list(data.keys())}")

    valid, err = validate(data)
    if not valid:
        return {"error": err}

    farmer = str(data.get("Farmer_Name", "Unknown Farmer")).strip() or "Unknown Farmer"
    location = str(data.get("Location", "Delhi")).strip() or "Delhi"
    area = float(data.get("Area_ha", 1.0))

    try:
        weather = get_weather(location)
        if weather:
            data["Temperature"] = weather.get("temperature", 25)
            data["Rainfall"] = weather.get("rainfall", 0)
    except Exception as e:
        logger.warning(f"Weather skip: {e}")
        data.setdefault("Temperature", 25)
        data.setdefault("Rainfall", 0)

    try:
        loss_result = predict_losses(data)
        total_loss = loss_result["total_loss"]
        n_loss = loss_result["nitrogen_loss"]
        ml_source = loss_result.get("source", "ml_model")
        logger.info(f"Prediction [{ml_source}]: total={total_loss}, nitrogen={n_loss}")
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        import traceback; traceback.print_exc()
        return {"error": f"Prediction failed: {str(e)}"}

    carbon_val, carbon_risk = calculate_carbon(n_loss)
    soil_score, soil_grade = soil_health(data)
    recs = recommendations(data, n_loss, total_loss)
    credits = calculate_credits(carbon_val, area)

    result = {
        "farmer": farmer,
        "location": location,
        "area_ha": area,
        "crop_type": data.get("Crop_Type", "N/A"),
        "soil_type": data.get("Soil_Type", "N/A"),
        "fertilizer": {
            "total_loss": total_loss,
            "nitrogen_loss": n_loss,
            "loss_percentage": round(
                (total_loss / max(float(data.get("Application_Rate", 150)), 1)) * 100, 1
            ),
        },
        "carbon": {
            "value": carbon_val,
            "risk": carbon_risk,
            "unit": "kg CO2-eq/ha",
        },
        "soil": {
            "score": soil_score,
            "grade": soil_grade,
        },
        "credits": credits,
        "recommendations": recs,
        "weather": {
            "temperature": data.get("Temperature", 25),
            "rainfall": data.get("Rainfall", 0),
        },
        "ml_source": ml_source,
    }

    user_id = get_user_id_by_username(username)
    save_record(user_id, farmer, location, result)

    return result
