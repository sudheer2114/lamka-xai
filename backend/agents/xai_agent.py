"""
LAMKA-XAI Explainability Agent
Handles generation of explanations and reasoning traces.
"""
from typing import List, Optional, Dict, Any
import logging

from models.schemas import (
    XAIExplanation, 
    RetrievedSource, 
    ReasoningStep,
    LocationInfo
)

logger = logging.getLogger(__name__)


class XAIAgent:
    """
    Agent responsible for:
    1. Generating explainability reports
    2. Calculating confidence scores
    3. Creating reasoning traces
    4. Source attribution
    """
    
    def __init__(self):
        pass
    
    def generate_explanation(
        self,
        reasoning_steps: List[ReasoningStep],
        sources: List[RetrievedSource],
        confidence: float,
        location: Optional[LocationInfo] = None,
        detected_language: str = "en"
    ) -> XAIExplanation:
        """
        Generate a comprehensive XAI explanation.
        
        Args:
            reasoning_steps: Steps from Chain-of-Thought reasoning
            sources: Retrieved sources used for the answer
            confidence: Confidence score from LLM
            location: User's location
            detected_language: Language of the query
            
        Returns:
            XAIExplanation object
        """
        # Calculate adjusted confidence based on source quality
        adjusted_confidence = self._calculate_adjusted_confidence(
            base_confidence=confidence,
            sources=sources
        )
        
        # Generate location relevance explanation
        location_relevance = self._explain_location_relevance(location, sources)
        
        # Map language code to name
        language_names = {
            "en": "English",
            "hi": "Hindi (हिन्दी)",
            "te": "Telugu (తెలుగు)"
        }
        
        return XAIExplanation(
            reasoning_steps=reasoning_steps,
            sources_used=sources,
            confidence_score=adjusted_confidence,
            location_relevance=location_relevance,
            language_detected=language_names.get(detected_language, detected_language)
        )
    
    def _calculate_adjusted_confidence(
        self,
        base_confidence: float,
        sources: List[RetrievedSource]
    ) -> float:
        """
        Adjust confidence based on source quality and quantity.
        
        Factors:
        - Number of relevant sources
        - Average relevance score of sources
        - Base LLM confidence
        """
        if not sources:
            # No sources means lower confidence
            return min(base_confidence * 0.6, 0.5)
        
        # Calculate average source relevance
        avg_relevance = sum(s.relevance_score for s in sources) / len(sources)
        
        # Weight factors
        source_factor = min(len(sources) / 3, 1.0)  # Up to 3 sources give full credit
        relevance_factor = avg_relevance
        
        # Combined confidence
        adjusted = (
            base_confidence * 0.5 +
            source_factor * 0.25 +
            relevance_factor * 0.25
        )
        
        return round(min(max(adjusted, 0.0), 1.0), 2)
    
    def _explain_location_relevance(
        self,
        location: Optional[LocationInfo],
        sources: List[RetrievedSource]
    ) -> str:
        """Generate explanation of how location affected the response."""
        if not location:
            return "No location context was provided. Response includes general information applicable across India."
        
        state = location.state or "Unknown state"
        city = location.city or "Unknown city"
        
        # Check if any sources are location-specific
        location_specific_sources = []
        central_sources = []
        
        for source in sources:
            source_state = source.metadata.get("state", "")
            if source_state.lower() == state.lower():
                location_specific_sources.append(source.source_name)
            elif source_state.lower() == "central":
                central_sources.append(source.source_name)
        
        explanation_parts = [f"Response tailored for user in {city}, {state}."]
        
        if location_specific_sources:
            explanation_parts.append(
                f"Included {len(location_specific_sources)} state-specific source(s): {', '.join(location_specific_sources[:2])}"
            )
        
        if central_sources:
            explanation_parts.append(
                f"Also included {len(central_sources)} central government scheme(s) applicable nationwide."
            )
        
        if not location_specific_sources and not central_sources:
            explanation_parts.append(
                "No location-specific schemes found. Provided general information."
            )
        
        return " ".join(explanation_parts)
    
    def format_explanation_for_display(
        self,
        explanation: XAIExplanation,
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Format explanation for user-friendly display.
        
        Args:
            explanation: XAI explanation object
            language: Target language for display
            
        Returns:
            Formatted dictionary for frontend display
        """
        # Confidence level description
        confidence = explanation.confidence_score
        if confidence >= 0.8:
            confidence_label = "High"
            confidence_color = "green"
        elif confidence >= 0.6:
            confidence_label = "Medium"
            confidence_color = "yellow"
        else:
            confidence_label = "Low"
            confidence_color = "red"
        
        # Format reasoning steps for display
        formatted_steps = []
        for step in explanation.reasoning_steps:
            formatted_steps.append({
                "number": step.step_number,
                "text": step.description,
                "evidence": step.evidence
            })
        
        # Format sources for display
        formatted_sources = []
        for source in explanation.sources_used:
            formatted_sources.append({
                "name": source.source_name,
                "relevance": f"{source.relevance_score * 100:.0f}%",
                "snippet": source.content[:200] + "..." if len(source.content) > 200 else source.content,
                "category": source.metadata.get("category", "General"),
                "state": source.metadata.get("state", "N/A")
            })
        
        return {
            "confidence": {
                "score": confidence,
                "label": confidence_label,
                "color": confidence_color,
                "percentage": f"{confidence * 100:.0f}%"
            },
            "reasoning": {
                "title": "How I arrived at this answer:",
                "steps": formatted_steps
            },
            "sources": {
                "title": "Sources Used:",
                "count": len(formatted_sources),
                "items": formatted_sources
            },
            "location": {
                "title": "Location Relevance:",
                "description": explanation.location_relevance
            },
            "language": {
                "detected": explanation.language_detected
            }
        }
    
    def generate_feedback_prompt(
        self,
        explanation: XAIExplanation
    ) -> str:
        """Generate a prompt asking for user feedback."""
        confidence = explanation.confidence_score
        
        if confidence < 0.6:
            return "I'm not very confident about this answer. Was this helpful? Please provide feedback to help me improve."
        elif confidence < 0.8:
            return "Was this information helpful? Your feedback helps me provide better responses."
        else:
            return "I hope this answered your question! Let me know if you need more details."


# Singleton instance
xai_agent = XAIAgent()
