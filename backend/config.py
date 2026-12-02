"""
LAMKA-XAI Configuration Module
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    google_maps_api_key: Optional[str] = os.getenv("GOOGLE_MAPS_API_KEY", None)
    weather_api_key: Optional[str] = os.getenv("WEATHER_API_KEY", None)
    
    # Twilio (WhatsApp)
    twilio_account_sid: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID", None)
    twilio_auth_token: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN", None)
    twilio_phone_number: Optional[str] = os.getenv("TWILIO_PHONE_NUMBER", None)
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./lamka_xai.db")
    
    # Application
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    
    # LLM Settings
    llm_model: str = "llama-3.1-8b-instant"  # Groq model
    llm_temperature: float = 0.3
    llm_max_tokens: int = 2048
    
    # Embedding Model (runs locally, no GPU needed)
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    
    # Supported Languages
    supported_languages: list = ["en", "hi", "te"]
    language_names: dict = {
        "en": "English",
        "hi": "Hindi", 
        "te": "Telugu"
    }
    
    # ChromaDB
    chroma_persist_directory: str = "./data/chroma_db"
    collection_name: str = "govt_schemes"
    
    class Config:
        env_file = ".env"


settings = Settings()
