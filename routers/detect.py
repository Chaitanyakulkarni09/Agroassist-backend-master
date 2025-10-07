import tempfile
from fastapi import APIRouter, UploadFile, File, HTTPException
from ultralytics import YOLO
from PIL import Image
import io
import os
from database import SessionLocal
from services.detection_service import get_disease_treatment

router = APIRouter()

# Load your YOLOv8 model (update with your trained model path)
MODEL_PATH = "models/best.pt"
model = YOLO(MODEL_PATH)

@router.post("/detect-disease")
async def detect_disease(file: UploadFile = File(...)):
    tmp_path = None
    db = SessionLocal()
    try:
        # Read uploaded image
        contents = await file.read()

        # Save temporarily for processing (optional, but can be useful for debugging)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        image = Image.open(io.BytesIO(contents)).convert("RGB")

        # Run detection
        results = model(image)

        # Get first prediction
        if len(results) == 0 or len(results[0].boxes) == 0:
            return {
                "disease": "Healthy / Unknown",
                "confidence": 0.0,
                "treatment": "No disease detected. Continue current care practices.",
                "prevention": "Maintain proper plant health through regular monitoring.",
                "organic": "Use preventive organic treatments like neem oil.",
                "symptoms": "No visible disease symptoms",
                "is_healthy": True
            }

        boxes = results[0].boxes
        confidences = boxes.conf.tolist()
        classes = boxes.cls.tolist()

        # Take top prediction
        top_idx = confidences.index(max(confidences))
        disease_name = model.names[int(classes[top_idx])]
        confidence = confidences[top_idx]

        # Get treatment information from database
        treatment_info = get_disease_treatment(disease_name)

        # Add confidence from detection
        treatment_info["confidence"] = confidence
        treatment_info["success"] = True

        return treatment_info

    except Exception as e:
        print(f"Detection error: {e}")
        raise HTTPException(status_code=500, detail=f"Disease detection failed: {str(e)}")

    finally:
        # Clean up resources
        db.close()
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except:
                pass


# Additional endpoint to get disease information without detection
@router.get("/disease-info/{disease_name}")
async def get_disease_info(disease_name: str):
    """Get treatment information for a specific disease"""
    db = SessionLocal()
    try:
        treatment_info = get_disease_treatment(disease_name)
        treatment_info["success"] = True
        return treatment_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get disease information: {str(e)}")
    finally:
        db.close()


# Endpoint to list all available diseases
@router.get("/diseases")
async def list_diseases():
    """Get list of all diseases that can be detected"""
    try:
        # Get class names from YOLO model
        diseases = list(model.names.values())
        return {
            "diseases": diseases,
            "total_count": len(diseases),
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list diseases: {str(e)}")