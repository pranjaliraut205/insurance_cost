from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import joblib

app = FastAPI()

# Allow frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load trained model
model = joblib.load("model.pkl")

# Input structure
class InsuranceInput(BaseModel):
    age: int
    gender: str
    bmi: float
    children: int
    smoker: str
    region: str


@app.post("/predict")
def predict(data: InsuranceInput):

    # Encode inputs (same as training)
    gender = 1 if data.gender == "male" else 0
    smoker = 1 if data.smoker == "yes" else 0

    region_map = {
        "southeast": 0,
        "southwest": 1,
        "northwest": 2,
        "northeast": 3
    }

    region = region_map[data.region]

    prediction = model.predict([[
        data.age,
        gender,
        data.bmi,
        data.children,
        smoker,
        region
    ]])

    return {
        "predicted_cost": round(float(prediction[0]), 2)
    }