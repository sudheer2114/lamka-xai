from sqlalchemy import Column, Integer, String, Float, Text, JSON
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class SchemeModel(Base):
    __tablename__ = "schemes"

    id = Column(String, primary_key=True)
    scheme_name = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    state = Column(String, index=True)
    category = Column(String, index=True)
    target_group = Column(String)
    eligibility_criteria = Column(JSON)  # Store as JSON
    benefits = Column(JSON)              # Store as JSON
    application_process = Column(JSON)   # Store as JSON
    official_link = Column(String)
    tags = Column(JSON)                  # Store list of tags as JSON

    def to_dict(self):
        # Flatten application_process if it exists
        app_process = self.application_process or {}
        
        return {
            "id": self.id,
            "scheme_name": self.scheme_name,
            "name": self.scheme_name, # Alias for frontend
            "description": self.description,
            "state": self.state,
            "category": self.category,
            "target_group": self.target_group,
            
            # Map DB fields to Frontend expected fields
            "eligibility": self.eligibility_criteria or [],
            "benefits": self.benefits or [],
            
            # Flattened fields
            "how_to_apply": app_process.get("how_to_apply", ""),
            "documents_required": app_process.get("documents_required", []),
            
            "official_link": self.official_link,
            "tags": self.tags
        }

class AnalyticsLog(Base):
    __tablename__ = "analytics_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(Float, nullable=False)
    query_text = Column(Text, nullable=False)
    detected_language = Column(String)
    response_language = Column(String)
    location_city = Column(String)
    location_state = Column(String)
    response_time_ms = Column(Float)
    
    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "query_text": self.query_text,
            "detected_language": self.detected_language,
            "response_language": self.response_language,
            "location_city": self.location_city,
            "location_state": self.location_state,
            "response_time_ms": self.response_time_ms
        }
