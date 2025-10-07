from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import query, speech, detect
from database import Base, engine
from pydub import AudioSegment
from pydantic import BaseModel
import joblib  # for loading ML model
import os

# Replace this with your actual ffmpeg.exe path
AudioSegment.converter = r"C:\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AgroAssist Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],            # dev only — restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(speech.router)
app.include_router(query.router)
app.include_router(detect.router)

# -------------------------
# Crop Recommendation API
# -------------------------

# Load your trained ML model
MODEL_PATH = "models/crop_recommendation_model.pkl"
if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
else:
    model = None
    print("Warning: Crop recommendation model not found!")

class CropInput(BaseModel):
    N: float
    P: float
    K: float
    ph: float
    rainfall: float

@app.post("/api/crop-recommendation")
def crop_recommendation(data: CropInput):
    if not model:
        return {"error": "Model not loaded."}
    features = [[data.N, data.P, data.K, data.ph, data.rainfall]]
    prediction = model.predict(features)[0]
    return {"recommended_crop": prediction}
