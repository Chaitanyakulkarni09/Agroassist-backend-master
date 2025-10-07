from models.detection_model import Disease
from database import SessionLocal
from sqlalchemy import func


def get_disease_treatment(disease_name: str):
    """Get treatment information from database"""
    db = SessionLocal()
    try:
        disease = db.query(Disease).filter(func.lower(Disease.disease_name) == func.lower(disease_name)).first()
        if disease:
            return {
                "disease": disease.disease_name,
                "disease_type": disease.disease_type,
                "treatment": disease.treatment,
                "prevention": disease.prevention,
                "organic": disease.organic_treatment,
                "symptoms": disease.symptoms,
                "affected_plants": disease.affected_plants
            }
        else:
            # Fallback for unknown diseases
            return {
                "disease": disease_name,
                "disease_type": "unknown",
                "treatment": "Consult with agricultural expert for specific treatment recommendations.",
                "prevention": "Practice crop rotation and maintain plant health through proper nutrition and watering.",
                "organic": "Use neem oil or copper-based organic treatments as preventive measures.",
                "symptoms": "Unknown",
                "affected_plants": []
            }
    except Exception as e:
        print(f"Database error: {e}")
        # Fallback response
        return get_fallback_treatment(disease_name)
    finally:
        db.close()


def get_fallback_treatment(disease_name: str):
    """Fallback treatment data if database is unavailable"""
    fallback_data = {
        "Tomato Bacterial Spot": {
            "treatment": "Apply copper-based bactericides. Remove infected plants.",
            "prevention": "Use disease-free seeds and practice crop rotation.",
            "organic": "Copper soap fungicides and neem oil applications."
        },
        "Tomato Early Blight": {
            "treatment": "Apply chlorothalonil or mancozeb fungicides.",
            "prevention": "Practice crop rotation and use resistant varieties.",
            "organic": "Baking soda spray and copper fungicide."
        },
        # Add fallbacks for other diseases...
    }

    if disease_name in fallback_data:
        return {
            "disease": disease_name,
            "treatment": fallback_data[disease_name]["treatment"],
            "prevention": fallback_data[disease_name]["prevention"],
            "organic": fallback_data[disease_name]["organic"]
        }
    else:
        return {
            "disease": disease_name,
            "treatment": "Consult agricultural expert for treatment recommendations.",
            "prevention": "Maintain plant health through proper care practices.",
            "organic": "Use organic treatments like neem oil or compost tea."
        }