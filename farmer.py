from fastapi import APIRouter, HTTPException, Depends
from db import get_connection
from core.security import get_current_user
import json

router = APIRouter()


@router.get("/farmer-data", summary="Get all prediction records for current user")
def get_farmer_data(current_user: str = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    # Get user ID
    cursor.execute("SELECT id FROM users WHERE username = ?", (current_user,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    cursor.execute("""
        SELECT id, farmer_name, location, crop_type, soil_type,
               total_loss, nitrogen_loss, carbon_emission, carbon_risk,
               soil_score, soil_grade, carbon_credits, recommendations, created_at
        FROM farmer_records
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 50
    """, (user["id"],))

    rows = cursor.fetchall()
    conn.close()

    records = []
    for row in rows:
        rec = dict(row)
        try:
            rec["recommendations"] = json.loads(rec["recommendations"] or "[]")
        except Exception:
            rec["recommendations"] = []
        records.append(rec)

    return {"records": records, "total": len(records)}


@router.get("/farmer-data/summary", summary="Get summary stats for current user")
def get_summary(current_user: str = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username = ?", (current_user,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    cursor.execute("""
        SELECT
            COUNT(*) as total_predictions,
            ROUND(AVG(total_loss), 2) as avg_total_loss,
            ROUND(AVG(nitrogen_loss), 2) as avg_n_loss,
            ROUND(AVG(carbon_emission), 2) as avg_carbon,
            ROUND(SUM(carbon_credits), 4) as total_credits,
            ROUND(AVG(soil_score), 1) as avg_soil_score
        FROM farmer_records
        WHERE user_id = ?
    """, (user["id"],))

    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {}
