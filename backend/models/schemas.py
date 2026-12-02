"""
LAMKA-XAI Pydantic Schemas for API Request/Response
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class Language(str, Enum):
    """Supported languages."""
    ENGLISH = "en"
    HINDI = "hi"
    TELUGU = "te"


class LocationInfo(BaseModel):
    """User location information."""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = "India"
    ip_address: Optional[str] = None


class QueryRequest(BaseModel):
    """Request schema for user queries."""
    query: str = Field(..., description="User's question in any supported language")
    location: Optional[LocationInfo] = None
    language_preference: Optional[Language] = None
    include_explanation: bool = Field(default=True, description="Include XAI explanation")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "తెలంగాణలో రైతు బంధు పథకం గురించి చెప్పండి",
                "location": {
                    "city": "Hyderabad",
                    "state": "Telangana",
                    "country": "India"
                },
                "include_explanation": True
            }
        }


class RetrievedSource(BaseModel):
    """A source document retrieved via RAG."""
    content: str
    source_name: str
    relevance_score: float
    metadata: Dict[str, Any] = {}


class ReasoningStep(BaseModel):
    """A single step in Chain-of-Thought reasoning."""
    step_number: int
    description: str
    evidence: Optional[str] = None


class XAIExplanation(BaseModel):
    """Explainable AI output."""
    reasoning_steps: List[ReasoningStep]
    sources_used: List[RetrievedSource]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    location_relevance: str
    language_detected: str


class QueryResponse(BaseModel):
    """Response schema for user queries."""
    answer: str
    original_query: str
    detected_language: str
    response_language: str
    location_context: Optional[LocationInfo] = None
    explanation: Optional[XAIExplanation] = None
    processing_time_ms: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "రైతు బంధు పథకం తెలంగాణ ప్రభుత్వం...",
                "original_query": "రైతు బంధు పథకం గురించి చెప్పండి",
                "detected_language": "te",
                "response_language": "te",
                "processing_time_ms": 1523.5
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    llm_status: str
    vector_db_status: str


class SchemeInfo(BaseModel):
    """Government scheme information."""
    id: str
    name: str = Field(..., alias="scheme_name")
    name_local: Optional[str] = None
    description: str
    eligibility: List[str]
    benefits: List[str]
    how_to_apply: str
    documents_required: List[str]
    state: str  # "Central" or state name
    category: str  # "Agriculture", "Education", etc.
    official_link: Optional[str] = None

    class Config:
        populate_by_name = True
