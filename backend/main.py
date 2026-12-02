from fastapi import FastAPI, HTTPException, Request, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uvicorn
import time
import os
from dotenv import load_dotenv

# Load environment variables FIRST
load_dotenv()

from agents.orchestrator_agent import OrchestratorAgent
from agents.location_agent import location_agent, LocationAgent
from agents.recommendation_agent import RecommendationAgent

from services.tts_service import tts_service
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="LAMKA-XAI Backend", version="1.0.0")

# Rate Limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
orchestrator_agent = OrchestratorAgent()
recommendation_agent = RecommendationAgent()

# Models
class QueryRequest(BaseModel):
    query: str
    location: Optional[Dict[str, Any]] = None
    language_preference: Optional[str] = "en"
    include_explanation: Optional[bool] = False
    image_base64: Optional[str] = None
    chat_history: Optional[List[Dict[str, str]]] = None

class RecommendRequest(BaseModel):
    profile: Dict[str, Any]

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    detected_language: str
    response_language: str
    processing_time_ms: float
    location_context: Optional[str] = None
    explanation: Optional[Dict[str, Any]] = None
    confidence_score: float

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "lamka-xai-backend"}

@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    start_time = time.time()
    
    try:
        # Location context integration
        location_context = None
        loc_info = None
        if request.location:
             from models.schemas import LocationInfo
             if isinstance(request.location, dict):
                 loc_info = LocationInfo(**request.location)
                 location_context = location_agent.get_location_context(loc_info)

        # Process query
        result = await orchestrator_agent.process(
            query=request.query,
            location=loc_info,
            target_language=request.language_preference,
            include_explanation=request.include_explanation,
            image_base64=request.image_base64,
            chat_history=request.chat_history
        )
        
        processing_time = (time.time() - start_time) * 1000
        
        return QueryResponse(
            answer=result["answer"],
            sources=result["sources"],
            detected_language=result["detected_language"],
            response_language=result["response_language"],
            processing_time_ms=processing_time,
            location_context=location_context,
            explanation=result.get("explanation"),
            confidence_score=result.get("confidence_score", 0.0)
        )

    except Exception as e:
        print(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/recommend")
async def recommend_schemes(request: RecommendRequest):
    try:
        recommendations = recommendation_agent.recommend_schemes(request.profile)
        return {"recommendations": recommendations}
    except Exception as e:
        print(f"Error generating recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schemes")
@limiter.limit("50/minute")
async def get_schemes(request: Request, state: Optional[str] = None, category: Optional[str] = None):
    # Use SQL Database Service
    from services.db_service_sql import sql_db_service
    
    if state or category:
        data = await sql_db_service.filter_schemes(state=state, category=category)
    else:
        data = await sql_db_service.get_all_schemes()
        
    # Convert result to list (helper handles serialization if needed)
    return {"schemes": data, "count": len(data)}

class LocationRequest(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None

@app.post("/api/detect-location")
@limiter.limit("20/minute")
async def detect_location_endpoint(request: Request, body: Optional[LocationRequest] = None):
    try:
        # Check if precise GPS coordinates were provided by the frontend
        if body and body.latitude is not None and body.longitude is not None:
             location_info = location_agent.reverse_geocode(body.latitude, body.longitude)
        else:
             # Fallback to IP detection
             client_ip = request.client.host
             location_info = await location_agent.detect_location_from_ip(client_ip)
        
        return {
            "status": "success", 
            "location": {
                "city": location_info.city,
                "state": location_info.state,
                "country": location_info.country,
                "latitude": location_info.latitude,
                "longitude": location_info.longitude
            }
        }
    except Exception as e:
        print(f"Location detection failed: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/api/stats")
async def get_stats():
    from services.db_service_sql import sql_db_service
    stats = await sql_db_service.get_analytics()
    # Ensure active_users is included (mock for now as we don't track sessions yet)
    stats["active_users"] = 12 # Mock active users for now
    return stats

# --- WHATSAPP INTEGRATION ---
from fastapi.responses import PlainTextResponse
from twilio.twiml.messaging_response import MessagingResponse

@app.post("/api/whatsapp")
async def whatsapp_webhook(
    Body: str = Form(...),
    From: str = Form(...)
):
    try:
        # Pass the incoming WhatsApp message to the orchestrator
        # WhatsApp doesn't send location, use default Hyderabad for now
        # Keep explanation False for concise SMS replies
        
        # We need a LocationInfo dict that the orchestrator expects format for
        location_data = {
            "city": "Hyderabad",
            "state": "Telangana",
            "country": "India",
            "latitude": 17.3850,
            "longitude": 78.4867
        }
        
        from models.schemas import LocationInfo
        loc_info = LocationInfo(**location_data)
        location_context = location_agent.get_location_context(loc_info)

        result = await orchestrator_agent.process(
            query=Body,
            location_context=location_context,
            target_language="en", # default to english, language agent overrides if needed
            include_explanation=False, # Concise
            image_base64=None
        )
        
        reply_text = result["answer"]
        
    except Exception as e:
        print(f"WhatsApp Error: {e}")
        reply_text = "I'm sorry, I'm having trouble processing your request right now. Please try again later."
        
    # Return TwiML response
    twiml = MessagingResponse()
    twiml.message(reply_text)
    
    return PlainTextResponse(str(twiml), status_code=200)

# --- RECOMMENDATION AGENT ---
class RecommendRequest(BaseModel):
    profile: Dict[str, Any]

recommendation_agent = RecommendationAgent()

@app.post("/api/recommend")
@limiter.limit("10/minute")
async def recommend_schemes(request: RecommendRequest):
    try:
        recommendations = await recommendation_agent.recommend_schemes(request.profile)
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- TTS ENDPOINT ---
# Mount static directory for audio files
os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

class TTSRequest(BaseModel):
    text: str
    language: str = "en"

@app.post("/api/tts")
async def generate_speech(request: TTSRequest):
    """Generate speech from text."""
    print(f"DEBUG: TTS Request - Lang: {request.language}, Text: {request.text[:50]}...")
    try:
        audio_url = tts_service.generate_audio(request.text, request.language)
        if not audio_url:
            raise HTTPException(status_code=500, detail="TTS Generation Failed")
            
        # Return full URL if needed, but relative works for same-origin
        return {"audio_url": audio_url}
    except Exception as e:
        print(f"TTS API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
