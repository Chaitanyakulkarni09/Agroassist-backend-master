from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form
from google.cloud import speech
from google.oauth2 import service_account
import os
import io
from pydub import AudioSegment
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize Google Cloud Speech Client
def get_speech_client():
    # Path to your service account key file
    creds_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "agroassist-472020-fcfd387f098d.json")

    if not os.path.exists(creds_path):
        raise Exception(f"Google credentials file not found at: {creds_path}")

    credentials = service_account.Credentials.from_service_account_file(creds_path)
    return speech.SpeechClient(credentials=credentials)


@router.post("/stt")
async def speech_to_text(file: UploadFile = File(...), language: str = Form("en-IN")):
    """Convert speech to text using Google Cloud Speech-to-Text"""
    try:
        logger.info(f"Received audio file: {file.filename}, language: {language}")

        # Debug: Print the received language
        print(f"DEBUG: Received language parameter: '{language}'")
        logger.info(f"Language received from client: {language}")

        # Read audio content
        content = await file.read()
        logger.info(f"Audio file size: {len(content)} bytes")

        # Convert M4A to WAV using pydub
        try:
            logger.info("Converting M4A to WAV using pydub...")
            audio = AudioSegment.from_file(io.BytesIO(content), format="m4a")

            # Optimize audio for speech recognition
            audio = audio.set_channels(1)  # Convert to mono
            audio = audio.set_frame_rate(16000)  # Set to 16kHz (optimal for speech)
            audio = audio.normalize()  # Normalize volume

            wav_buffer = io.BytesIO()
            audio.export(wav_buffer, format="wav", parameters=["-ac", "1", "-ar", "16000"])
            wav_content = wav_buffer.getvalue()
            logger.info("Audio conversion completed successfully")

        except Exception as conv_error:
            logger.error(f"Audio conversion failed: {conv_error}")
            # Fallback: use original content but this might not work well
            wav_content = content

        # Get Google Speech client
        client = get_speech_client()
        if client is None:
            logger.warning("Google Speech client not available, using mock response")
            return get_mock_response(language, False)

        # Configure Google Speech-to-Text
        audio_config = speech.RecognitionAudio(content=wav_content)

        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000,
            language_code=language,
            enable_automatic_punctuation=True,
            model="latest_short",  # Best for short utterances
            audio_channel_count=1,
            use_enhanced=True,  # Use enhanced model for better accuracy
        )

        # Detect speech
        logger.info("Sending request to Google Speech-to-Text...")
        response = client.recognize(config=config, audio=audio_config)
        logger.info("Received response from Google Speech-to-Text")

        if not response.results:
            logger.warning("No speech detected in audio")
            return {"text": "", "success": False, "error": "No speech detected"}

        # Combine all results
        transcript = " ".join(
            result.alternatives[0].transcript for result in response.results
        ).strip()

        logger.info(f"Speech-to-text result: '{transcript}'")
        return {"text": transcript, "success": True}

    except Exception as e:
        logger.error(f"Error in speech-to-text: {str(e)}")
        return get_mock_response(language, False, str(e))


def get_mock_response(language: str, success: bool = False, error: str = None):
    """Get mock response for fallback"""
    mock_responses = {
        "en-IN": "My wheat plants have yellow spots on leaves what should I do",
        "hi-IN": "मेरे गेहूं के पौधों की पत्तियों पर पीले धब्बे हैं मैं क्या करूं",
        "mr-IN": "माझ्या गहू च्या झाडांच्या पानावर पिवळे डाग आहेत मी काय करू",
        "ta-IN": "என் கோதுமை செடிகளின் இலைகளில் மஞ்சள் புள்ளிகள் உள்ளன நான் என்ன செய்ய வேண்டும்",
        "te-IN": "నా గోధుమ పంటల యొక్క ఆకులపై పసుపు మచ్చలు ఉన్నాయి నేను ఏమి చేయాలి",
        "kn-IN": "ನನ್ನ ಗೋಧಿ ಬೆಳೆಗಳ ಎಲೆಗಳ ಮೇಲೆ ಹಳದಿ ಚುಕ್ಕೆಗಳು ಇವೆ ನಾನು ಏನು ಮಾಡಬೇಕು",
        "ml-IN": "എന്റെ ഗോതമ്പ് ചെടികളുടെ ഇലകളിൽ മഞ്ഞ കളങ്ങൾ ഉണ്ട് ഞാൻ എന്തു ചെയ്യണം",
    }

    mock_text = mock_responses.get(language, mock_responses["en-IN"])

    response_data = {
        "text": mock_text,
        "success": success,
        "is_fallback": not success,
        "timestamp": datetime.now().isoformat()
    }

    if error:
        response_data["error"] = error

    return response_data


# Supported Indian languages
SUPPORTED_LANGUAGES = {
    "en": "en-IN",  # English (India)
    "hi": "hi-IN",  # Hindi
    "mr": "mr-IN",  # Marathi
    "ta": "ta-IN",  # Tamil
    "te": "te-IN",  # Telugu
    "kn": "kn-IN",  # Kannada
    "ml": "ml-IN",  # Malayalam
}


@router.get("/supported-languages")
async def get_supported_languages():
    return {"languages": SUPPORTED_LANGUAGES}


# Health check with detailed information
@router.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        client = get_speech_client()
        google_status = "connected" if client else "disconnected"

        # Test audio conversion
        test_audio = AudioSegment.silent(duration=1000)  # 1 second silence
        buffer = io.BytesIO()
        test_audio.export(buffer, format="wav")
        conversion_works = len(buffer.getvalue()) > 0

        return {
            "status": "healthy",
            "google_cloud_speech": google_status,
            "audio_conversion": "working" if conversion_works else "failed",
            "timestamp": datetime.now().isoformat(),
            "supported_languages": list(SUPPORTED_LANGUAGES.keys())
        }
    except Exception as e:
        return {
            "status": "degraded",
            "google_cloud_speech": "disconnected",
            "audio_conversion": "unknown",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }