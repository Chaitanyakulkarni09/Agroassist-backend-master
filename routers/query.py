from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from crud import query_crud
from schemas.query_schema import QueryCreate, QueryResponse
from typing import List
import joblib
import os
import numpy as np

router = APIRouter()

# Load the trained crop recommendation model
MODEL_PATH = os.path.join("models", "crop_recommendation_model.pkl")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Please train and save it first.")

model = joblib.load(MODEL_PATH)

@router.post("/ask", response_model=QueryResponse)
def ask_query(query: QueryCreate, db: Session = Depends(get_db)):
    """
    Takes a user query and predicts recommended crop if input looks like crop recommendation request.
    Otherwise, fallback to rule-based or generic response.
    """

    question_lower = query.question.lower()

    # Simple rule to detect if it's a crop recommendation query
    if any(word in question_lower for word in ["recommend", "crop", "plant"]):
        try:
            # Expecting features in the format: N,P,K,temperature,humidity,ph,rainfall
            # Example: "recommend crop for 90,42,43,20.5,82,6.5,202"
            values = [float(x) for x in question_lower.split() if x.replace(".", "", 1).isdigit()]
            
            if len(values) != 7:
                raise ValueError("Need 7 numeric inputs (N, P, K, temperature, humidity, ph, rainfall).")

            features = np.array(values).reshape(1, -1)
            prediction = model.predict(features)[0]
            answer = f"Recommended crop: {prediction}"

        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid input format. Error: {str(e)}")

    else:
        # Fallback to simple rule-based answer
        if "tomato" in question_lower:
            answer = "Possible nitrogen deficiency. Add urea fertilizer."
        else:
            answer = "We are analyzing your query, please wait for expert advice."

    return query_crud.create_query(db, query.question, answer)


@router.get("/queries", response_model=List[QueryResponse])
def get_all_queries(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """
    Fetch all stored queries from DB.
    """
    return query_crud.get_queries(db, skip=skip, limit=limit)
