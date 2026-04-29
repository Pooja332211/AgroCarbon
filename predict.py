from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class PredictRequest(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    rainfall: float

@router.post("/api/predict/guest")
def predict(data: PredictRequest):
    result = (
        data.nitrogen * 0.3 +
        data.phosphorus * 0.2 +
        data.potassium * 0.2 +
        data.rainfall * 0.1
    )
    return {"prediction": round(result, 2)}