"""
LAMKA-XAI LLM Agent
Handles LLM inference using Groq API with Chain-of-Thought reasoning.
"""
from groq import Groq
from typing import List, Optional, Dict, Any
import logging
import json

from config import settings
from models.schemas import RetrievedSource, LocationInfo, ReasoningStep
from utils.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class LLMAgent:
    """
    Agent responsible for:
    1. Generating responses using Groq LLM
    2. Implementing Chain-of-Thought reasoning
    3. Producing explainable outputs
    """
    
    def __init__(self):
        self.client = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Groq client."""
        try:
            if not settings.groq_api_key:
                raise ValueError("GROQ_API_KEY not set in environment variables")
            
            self.client = Groq(api_key=settings.groq_api_key)
            logger.info("Groq LLM client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize LLM agent: {e}")
            raise
    
    async def generate_response(
        self,
        query: str,
        retrieved_sources: List[RetrievedSource],
        location: Optional[LocationInfo] = None,
        language: str = "en",
        include_cot: bool = True,
        is_general_chat: bool = False,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a response with Chain-of-Thought reasoning.
        Supports multi-turn conversation via chat_history.
        """
        try:
            # Build location context
            location_context = ""
            if location:
                location_context = f"""
User's Location:
- City: {location.city or 'Unknown'}
- State: {location.state or 'Unknown'}
- Country: {location.country or 'India'}
"""

            # Select Prompts based on mode
            if is_general_chat:
                # GENERAL CHAT MODE
                system_prompt = PromptTemplates.get_general_chat_prompt(language)
                user_prompt = f"""
{location_context}

User Question: {query}
"""
            else:
                # SCHEME RAG MODE
                system_prompt = PromptTemplates.get_system_prompt(language)
                
                # Build context from retrieved sources
                context = self._build_context(retrieved_sources)
                coords_str = ""
                if location and getattr(location, "latitude", None) and getattr(location, "longitude", None):
                    coords_str = f"\n- Coordinates: {location.latitude}, {location.longitude}"
                
                location_context_rag = f"""
User's Location:
- City: {location.city if location and getattr(location, 'city', None) else 'Unknown'}
- State: {location.state if location and getattr(location, 'state', None) else 'Unknown'}
- Country: {location.country if location and getattr(location, 'country', None) else 'India'}{coords_str}

INSTRUCTION: Any scheme in the context that matches the user's STATE ({location.state if location else 'Unknown'}) or COUNTRY ({location.country if location else 'India'}) is highly relevant to them. Do not say that you lack information for their specific City; present the State and Central schemes as the answer. You may mention their exact coordinates if precision is requested.
""" if location else ""

                # Build the user prompt with CoT instructions
                if include_cot:
                    user_prompt = PromptTemplates.get_cot_prompt(
                        query=query,
                        context=context,
                        location_context=location_context_rag,
                        language=language
                    )
                else:
                    user_prompt = f"""
Context Information:
{context}

{location_context_rag}

User Question: {query}

Please provide a helpful, accurate response based on the context provided.
"""
            
            # Build messages array with conversation history
            messages = [{"role": "system", "content": system_prompt}]
            
            # Inject chat history (last 10 messages max to stay within token limits)
            if chat_history:
                history_slice = chat_history[-10:]
                for msg in history_slice:
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    if role in ("user", "assistant") and content:
                        messages.append({"role": role, "content": content})
            
            # Add the current user prompt
            messages.append({"role": "user", "content": user_prompt})
            
            # Call Groq API
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=messages,
                temperature=settings.llm_temperature,
                max_tokens=settings.llm_max_tokens,
                response_format={"type": "json_object"} if include_cot else None
            )
            
            raw_response = response.choices[0].message.content
            
            # Parse the response to extract reasoning and answer
            if include_cot:
                parsed = self._parse_cot_response(raw_response)
            else:
                parsed = {
                    "answer": raw_response,
                    "reasoning_steps": [],
                    "confidence": 0.7
                }
            
            return parsed
            
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            return {
                "answer": "I apologize, but I encountered an error processing your request. Please try again.",
                "reasoning_steps": [],
                "confidence": 0.0
            }
    
    def _build_context(self, sources: List[RetrievedSource]) -> str:
        """Build context string from retrieved sources."""
        if not sources:
            return "No specific context available. Please provide general information."
        
        context_parts = []
        for i, source in enumerate(sources, 1):
            context_parts.append(f"""
Source {i}: {source.source_name}
Relevance Score: {source.relevance_score}
Content: {source.content}
""")
        
        return "\n".join(context_parts)
    
    def _parse_cot_response(self, response: str) -> Dict[str, Any]:
        """
        Parse Chain-of-Thought JSON response.
        Handles Markdown code blocks and extra text.
        """
        reasoning_steps = []
        answer = response
        confidence = 0.75
        
        try:
            # 1. Strip Markdown code blocks
            cleaned_response = response.strip()
            if "```json" in cleaned_response:
                cleaned_response = cleaned_response.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned_response:
                cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
            
            # 2. Extract JSON object (find first { and last })
            start_idx = cleaned_response.find("{")
            end_idx = cleaned_response.rfind("}")
            
            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                json_str = cleaned_response[start_idx : end_idx + 1]
                
                # 3. Parse JSON
                data = json.loads(json_str)
                
                answer = data.get("answer", response)
                confidence = data.get("confidence_score", 0.75)
                
                steps = data.get("reasoning_steps", [])
                for i, step_text in enumerate(steps, 1):
                    # Handle if step is a dict or string
                    desc = step_text if isinstance(step_text, str) else str(step_text)
                    reasoning_steps.append(ReasoningStep(
                        step_number=i,
                        description=desc,
                        evidence=None
                    ))
            else:
                logger.warning(f"No JSON object found in response: {response[:100]}...")

        except json.JSONDecodeError:
            logger.warning(f"Failed to parse CoT JSON. Raw input: {response[:100]}...")
            # Fallback: Treat whole response as answer
            answer = response
            
        except Exception as e:
            logger.warning(f"Error processing CoT data: {e}")
        
        return {
            "answer": answer,
            "reasoning_steps": reasoning_steps,
            "confidence": min(max(float(confidence), 0.0), 1.0)
        }
    
    async def translate_response(
        self, 
        text: str, 
        target_language: str
    ) -> str:
        """
        Use LLM to translate response to target language.
        Better quality than Google Translate for Indic languages.
        """
        if target_language == "en":
            return text
        
        lang_name = {"hi": "Hindi", "te": "Telugu"}.get(target_language, "Hindi")
        
        try:
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a professional translator. Translate the following text to {lang_name}. Preserve the meaning and tone. Only output the translation, nothing else."
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                temperature=0.2,
                max_tokens=settings.llm_max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Translation via LLM failed: {e}")
            return text
    
    def health_check(self) -> bool:
        """Check if LLM service is available."""
        try:
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=10
            )
            return True
        except Exception as e:
            logger.error(f"LLM health check failed: {e}")
            return False


# Singleton instance
llm_agent = LLMAgent()
