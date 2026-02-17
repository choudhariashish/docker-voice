#!/usr/bin/env python3
"""
Whisper STT REST API Server
Accepts audio files via HTTP POST and returns transcribed text
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from faster_whisper import WhisperModel
import os
import tempfile
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Whisper STT API",
    description="Speech-to-Text API using OpenAI's Whisper",
    version="1.0.0"
)

# Global model variable (loaded once on startup)
model = None
current_model_size = "base"

def load_model(model_size: str = "base"):
    """Load or reload the Whisper model"""
    global model, current_model_size

    if model is None or model_size != current_model_size:
        logger.info(f"Loading Whisper model: {model_size}")
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        current_model_size = model_size
        logger.info(f"Model {model_size} loaded successfully")

    return model

@app.on_event("startup")
async def startup_event():
    """Load the default model on startup"""
    load_model("base")
    logger.info("Whisper STT API Server started successfully")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Whisper STT API",
        "model": current_model_size,
        "endpoints": {
            "transcribe": "/transcribe (POST)",
            "health": "/health (GET)",
            "docs": "/docs (GET)"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "current_model": current_model_size
    }

@app.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    model_size: Optional[str] = Form("base"),
    language: Optional[str] = Form(None),
    response_format: Optional[str] = Form("text")
):
    """
    Transcribe an audio file to text

    Parameters:
    - file: Audio file (MP3, WAV, M4A, FLAC, etc.)
    - model_size: Whisper model size (tiny, base, small, medium, large) - default: base
    - language: Language code (en, es, fr, etc.) - default: auto-detect
    - response_format: Response format (text, json, verbose_json) - default: text

    Returns:
    - Transcribed text or detailed JSON response
    """

    # Validate model size
    valid_models = ["tiny", "base", "small", "medium", "large"]
    if model_size not in valid_models:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model_size. Must be one of: {', '.join(valid_models)}"
        )

    # Validate response format
    valid_formats = ["text", "json", "verbose_json"]
    if response_format not in valid_formats:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid response_format. Must be one of: {', '.join(valid_formats)}"
        )

    temp_file_path = None

    try:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        logger.info(f"Processing file: {file.filename} ({len(content)} bytes)")

        # Load model (will reuse if already loaded with same size)
        whisper_model = load_model(model_size)

        # Transcribe
        logger.info(f"Transcribing with model={model_size}, language={language}")
        segments, info = whisper_model.transcribe(
            temp_file_path,
            beam_size=5,
            language=language
        )

        # Collect segments
        segments_list = []
        full_text = []

        for segment in segments:
            segment_data = {
                "start": round(segment.start, 2),
                "end": round(segment.end, 2),
                "text": segment.text.strip()
            }
            segments_list.append(segment_data)
            full_text.append(segment.text.strip())

        transcription = " ".join(full_text)

        logger.info(f"Transcription completed: {len(transcription)} characters")

        # Return response based on format
        if response_format == "text":
            return JSONResponse(content={"text": transcription})

        elif response_format == "json":
            return JSONResponse(content={
                "text": transcription,
                "language": info.language,
                "duration": round(info.duration, 2)
            })

        else:  # verbose_json
            return JSONResponse(content={
                "text": transcription,
                "segments": segments_list,
                "language": info.language,
                "language_probability": round(info.language_probability, 4),
                "duration": round(info.duration, 2),
                "model": current_model_size
            })

    except Exception as e:
        logger.error(f"Transcription error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")

    finally:
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            logger.info(f"Cleaned up temporary file: {temp_file_path}")

@app.post("/model/load")
async def load_new_model(model_size: str = Form(...)):
    """
    Load a different Whisper model

    Parameters:
    - model_size: Model size to load (tiny, base, small, medium, large)
    """
    valid_models = ["tiny", "base", "small", "medium", "large"]
    if model_size not in valid_models:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model_size. Must be one of: {', '.join(valid_models)}"
        )

    try:
        load_model(model_size)
        return {
            "status": "success",
            "message": f"Model '{model_size}' loaded successfully",
            "current_model": current_model_size
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load model: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
