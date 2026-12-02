from typing import Dict, Any, Optional, List
import logging
import time

from agents.language_agent import language_agent
from agents.retrieval_agent import retrieval_agent
from agents.llm_agent import llm_agent
from agents.location_agent import location_agent 
from models.schemas import LocationInfo
from services.cache_service import CacheService
from services.database_service import DatabaseService

logger = logging.getLogger(__name__)

class OrchestratorAgent:
    """
    Main Orchestrator Agent (Compliance: Slide 16 Dataflow Diagram).
    Handles the end-to-end query pipeline:
    1. Language detection & translation (Multilingual NLP Agent)
    2. Context retrieval (Location Context Agent)
    3. Knowledge Retrieval (Knowledge Retrieval Agent)
    4. Reasoning & Response (XAI Reasoning Agent)
    """
    
    def __init__(self):
        self.cache = CacheService()
        self.db = DatabaseService()
        logger.info("Orchestrator Agent initialized with Mock Redis & Postgres services.")

    async def process(
        self, 
        query: str, 
        location: Optional[LocationInfo] = None, 
        target_language: str = "en", 
        include_explanation: bool = False,
        image_base64: Optional[str] = None,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Process the user query through the agent pipeline.
        """
        start_time = time.time()
        logger.info(f"Orchestrator: Received query: {query}")
        
        # 1. Detect source language
        logger.info("Orchestrator: Routing to Multilingual NLP Agent for detection...")
        detected_lang = language_agent.detect_language(query)
        logger.info(f"Orchestrator: Detected language: {detected_lang}")
        
        # 2. Translate to English for processing if needed
        english_query = query
        if detected_lang != "en":
            logger.info("Orchestrator: Requesting translation to English...")
            english_query = await language_agent.translate_to_english(query, detected_lang)
            logger.info(f"Orchestrator: Translated query: {english_query}")
            
        # 3. Vision API Interception
        if image_base64:
            logger.info("Orchestrator: Image detected -> Routing to Vision Agent")
            from agents.vision_agent import vision_agent
            
            vision_response = await vision_agent.process_image(english_query, image_base64)
            
            # Helper to format steps for UI
            steps = []
            for i, step in enumerate(vision_response["reasoning_steps"], 1):
                steps.append({
                    "step_number": i,
                    "description": step
                })
                
            final_response_lang = target_language if target_language else "en"
            if detected_lang != "en" and target_language == "en":
                final_response_lang = detected_lang
                
            return {
                "answer": await llm_agent.translate_response(vision_response["answer"], final_response_lang) if final_response_lang != "en" else vision_response["answer"],
                "sources": [],
                "explanation": {
                    "reasoning_steps": steps,
                    "sources_used": [],
                    "confidence_score": 0.95,
                    "location_relevance": "N/A for direct image analysis"
                },
                "detected_language": detected_lang,
                "response_language": final_response_lang
            }
            
        # 4. Classify Intent (Routing) for Text
        # Simple heuristic for MVP
        
        SCHEME_KEYWORDS = [
            "scheme", "yojana", "fund", "apply", "eligibility", "benefit", 
            "government", "subsidy", "loan", "pension", "scholarship",
            "rythu", "kisan", "awas", "health", "insurance", "rs", "rupees",
            "pathakam", "ammavodi", "kalyana", "shadi", "location", "coordinate",
            "city", "place", "exact", "align"
        ]
        
        AGRI_KEYWORDS = [
            "price", "rate", "cost", "mandi", "market", "crop", "sow", 
            "plant", "fertilizer", "pest", "disease", "cotton", "paddy", 
            "chilli", "turmeric", "onion", "tomato", "weather", "rain", 
            "temperature", "forecast", "climate", "hot", "cold"
        ]
        
        # Check Agri first (more specific)
        is_agri_query = any(kw in english_query.lower() for kw in AGRI_KEYWORDS)
        
        # Determine response language: prefer user's explicitly detected language if they speak it
        # Otherwise, fall back to target_language.
        final_response_lang = target_language if target_language else "en"
        # Intelligent override: If the user inputs in a specific language, reply in that language
        # even if the UI dropdown is left at default 'en'.
        if detected_lang != "en" and target_language == "en":
            final_response_lang = detected_lang
            
        if is_agri_query:
            logger.info("Orchestrator: Intent Classification -> AGRI_DOMAIN")
            from agents.agri_agent import agri_agent
            
            agri_response = await agri_agent.process_query(english_query, location_context)
            
            # Helper to format steps for UI
            steps = []
            for i, step in enumerate(agri_response["reasoning_steps"], 1):
                steps.append({
                    "step_number": i,
                    "description": step
                })
                
            return {
                "answer": await llm_agent.translate_response(agri_response["answer"], final_response_lang) if final_response_lang != "en" else agri_response["answer"],
                "sources": [], # Agri agent doesn't use RAG sources yet
                "explanation": {
                    "reasoning_steps": steps,
                    "sources_used": [],
                    "confidence_score": agri_response["confidence_score"],
                    "location_relevance": "Used simulated market data."
                },
                "detected_language": detected_lang,
                "response_language": final_response_lang
            }

        is_scheme_query = any(kw in english_query.lower() for kw in SCHEME_KEYWORDS)
        logger.info(f"Orchestrator: Intent Classification -> {'SCHEME_RAG' if is_scheme_query else 'GENERAL_CHAT'}")
        
        # Build string context if we need it for logging or queries
        location_context_str = location_agent.get_location_context(location) if location else None
        
        sources = []
        RELEVANCE_THRESHOLD = 0.05
        
        if is_scheme_query:
            # 4a. Retrieve context from local DB (location-filtered first)
            logger.info("Orchestrator: Requesting relevant documents from Knowledge Retrieval Agent...")
            
            search_state = location.state if location else None
            search_city = location.city if location else None
                    
            if search_state or search_city:
                logger.info(f"Orchestrator: Using location filter for city: {search_city}, state: {search_state}")
                sources = retrieval_agent.search_with_location_filter(english_query, state=search_state, city=search_city, n_results=5)
            else:
                sources = retrieval_agent.search(english_query, n_results=5)
            
            # 4b. Check if location-filtered DB results are strong enough
            best_score = max((s.relevance_score for s in sources), default=0.0)
            logger.info(f"Orchestrator: Best location-filtered DB score: {best_score}")
            print(f">>> RELEVANCE CHECK: best_score={best_score}, threshold={RELEVANCE_THRESHOLD}, will_fallback={best_score < RELEVANCE_THRESHOLD}")
            
            if best_score < RELEVANCE_THRESHOLD or not sources:
                # Location filter missed the scheme (e.g., user in Telangana asks about AP scheme)
                # Try unfiltered DB search before falling back to web
                logger.info("Orchestrator: Weak location-filtered results → Trying UNFILTERED DB search...")
                unfiltered_sources = retrieval_agent.search(english_query, n_results=5)
                unfiltered_best = max((s.relevance_score for s in unfiltered_sources), default=0.0)
                logger.info(f"Orchestrator: Best unfiltered DB score: {unfiltered_best}")
                
                if unfiltered_best >= RELEVANCE_THRESHOLD:
                    sources = unfiltered_sources
                    logger.info("Orchestrator: Found relevant results in unfiltered DB search.")
                else:
                    # DB has no good match anywhere → fallback to Web Search
                    logger.info("Orchestrator: DB has no match → Triggering WEB SEARCH fallback...")
                    from services.web_search_service import web_search_service
                    web_sources = web_search_service.search(english_query, max_results=5)
                    
                    if web_sources:
                        sources = web_sources
                        used_web_search = True
                        logger.info(f"Orchestrator: Using {len(web_sources)} web results instead of DB.")
                    else:
                        logger.info("Orchestrator: Web search also returned no results. Using DB results as-is.")
        else:
            logger.info("Orchestrator: Skipping RAG for General Chat.")

        # 5. Generate Answer
        logger.info("Orchestrator: Sending context and query to XAI Reasoning Agent...")
        
        effective_query = english_query
        if location_context_str:
            effective_query = f"{english_query}\n\nContext: {location_context_str}"

        response_data = await llm_agent.generate_response(
            query=effective_query,
            retrieved_sources=sources,
            location=location,
            language=target_language if target_language else detected_lang,
            include_cot=include_explanation, 
            is_general_chat=not is_scheme_query,
            chat_history=chat_history
        )
        
        answer = response_data["answer"]
        
        
        
        logger.info("Orchestrator: Finalizing response...")
        
        # Define final_response_lang before usage in logging
        final_response_lang = target_language if target_language else detected_lang

        # Calculate response time
        response_time = (time.time() - start_time) * 1000
        
        # Log to Database (Async)
        from services.db_service_sql import sql_db_service
        
        # safely get location strings
        loc_city = location.city if location else "Unknown"
        loc_state = location.state if location else "Unknown"

        await sql_db_service.log_query({
            "query": query,
            "detected_language": detected_lang,
            "response_language": final_response_lang,
            "location_city": loc_city,
            "location_state": loc_state,
            "response_time_ms": response_time
        })
        
        # Mock logging removed
        # await self.db.log_session({"query": query, "response": answer})
        
        return {
            "answer": answer,
            "sources": [s.source_name for s in sources],
            "detected_language": detected_lang,
            "response_language": final_response_lang,
            "explanation": {
                "reasoning_steps": [s.dict() for s in response_data.get("reasoning_steps", [])],
                "sources_used": [
                    {
                        "source_name": s.source_name,
                        "content": s.content,
                        "relevance_score": s.relevance_score,
                        "metadata": s.metadata
                    } for s in sources
                ],
                "confidence_score": response_data.get("confidence", 0.0),
                "location_relevance": f"Personalized for {location.city}, {location.state}" if location else "General information (Location not provided)"
            } if include_explanation else None,
            "confidence_score": response_data.get("confidence", 0.0)
        }
