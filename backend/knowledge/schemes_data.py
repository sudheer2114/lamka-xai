"""
LAMKA-XAI Government Schemes Knowledge Base
Data is loaded from backend/data/schemes.json
"""
import json
import os
import logging

logger = logging.getLogger(__name__)

from models.schemas import SchemeInfo
from pydantic import ValidationError

def load_schemes():
    """Load schemes from the JSON data file."""
    try:
        # Path relative to this file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_path = os.path.join(current_dir, '..', 'data', 'schemes.json')
        
        if not os.path.exists(data_path):
            logger.error(f"Schemes data file not found at {data_path}")
            return []
            
        with open(data_path, 'r', encoding='utf-8') as f:
            schemes_data = json.load(f)

        validated_schemes = []
        for s in schemes_data:
            try:
                # Validate and convert to SchemeInfo object
                scheme = SchemeInfo(**s)
                validated_schemes.append(scheme)
            except ValidationError as ve:
                logger.error(f"Skipping invalid scheme data: {ve}")
                
        logger.info(f"Loaded {len(validated_schemes)} schemes from database")
        return validated_schemes
        
    except Exception as e:
        logger.error(f"Failed to load schemes data: {e}")
        return []

# Load data on module import
GOVERNMENT_SCHEMES = load_schemes()


def get_all_schemes():
    """Return all schemes in the knowledge base."""
    return GOVERNMENT_SCHEMES


def get_schemes_by_state(state: str):
    """Filter schemes by state or return central schemes."""
    if not state:
        return []
        
    state_lower = state.lower()
    return [s for s in GOVERNMENT_SCHEMES 
            if s.state.lower() == state_lower or s.state.lower() == "central"]


def get_schemes_by_category(category: str):
    """Filter schemes by category."""
    if not category:
        return []
        
    category_lower = category.lower()
    return [s for s in GOVERNMENT_SCHEMES 
            if s.category.lower() == category_lower]
