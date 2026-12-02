"""
LAMKA-XAI Database Models and Connection
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import settings

# Create engine
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class QueryLog(Base):
    """Log of all user queries for analytics."""
    __tablename__ = "query_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    response = Column(Text)
    detected_language = Column(String(10))
    response_language = Column(String(10))
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    processing_time_ms = Column(Float)
    confidence_score = Column(Float)
    sources_used = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class FeedbackLog(Base):
    """User feedback on responses."""
    __tablename__ = "feedback_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    query_log_id = Column(Integer)
    rating = Column(Integer)  # 1-5
    feedback_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for getting database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
