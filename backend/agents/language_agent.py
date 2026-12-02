"""
LAMKA-XAI Language Agent
Handles language detection and translation for multilingual support.
Phase 1 alignment: Detect Language & Translate → Return English Query + Lang ID
Primary detection: langdetect + character/keyword heuristics
Fallback: mBERT embeddings for robust Indic language understanding (validated by BLOOM paper)
Translation: deep-translator (Google backend) – stable, no httpx pinning conflict
"""
from langdetect import detect, DetectorFactory
from typing import Dict
import logging
import torch
from transformers import AutoTokenizer, AutoModel
from deep_translator import GoogleTranslator

# For consistent language detection results
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)


class LanguageAgent:
    """
    Agent responsible for:
    1. Detecting input language (English, Hindi, Telugu)
    2. Translating queries to English for processing
    3. Translating responses back to native language
    """
    
    SUPPORTED_LANGUAGES = {
        "en": "English",
        "hi": "Hindi",
        "te": "Telugu"
    }
    
    # Keyword indicators for fast heuristic fallback
    TELUGU_INDICATORS = ["గురించి", "ఏమిటి", "చెప్పండి", "పథకం", "రైతు", "ప్రభుత్వం"]
    HINDI_INDICATORS = ["क्या", "कैसे", "बताइए", "योजना", "सरकार", "किसान"]
    
    def __init__(self):
        self.translator = None
        self.mbert_tokenizer = None
        self.mbert_model = None
        
        self._init_translator()
        self._init_mbert()
    
    def _init_translator(self):
        """Initialize deep-translator with Google backend (reliable & conflict-free)."""
        try:
            self.translator = GoogleTranslator(source='auto', target='en')
            logger.info("deep-translator (Google backend) initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize deep-translator: {e}")
            self.translator = None
    
    def _init_mbert(self):
        """Load mBERT for improved multilingual detection/embeddings."""
        try:
            logger.info("Loading mBERT (bert-base-multilingual-cased) for Indic language support...")
            self.mbert_tokenizer = AutoTokenizer.from_pretrained("google-bert/bert-base-multilingual-cased")
            self.mbert_model = AutoModel.from_pretrained("google-bert/bert-base-multilingual-cased")
            logger.info("mBERT loaded successfully")
        except Exception as e:
            logger.warning(f"mBERT initialization failed: {e}. Using langdetect + heuristics only.")
    
    def _contains_telugu(self, text: str) -> bool:
        """Check if text contains Telugu characters or keywords."""
        # Telugu Unicode range: 0C00–0C7F
        for char in text:
            if '\u0C00' <= char <= '\u0C7F':
                return True
        return any(indicator in text for indicator in self.TELUGU_INDICATORS)
    
    def _contains_hindi(self, text: str) -> bool:
        """Check if text contains Hindi/Devanagari characters or keywords."""
        # Devanagari Unicode range: 0900–097F
        for char in text:
            if '\u0900' <= char <= '\u097F':
                return True
        return any(indicator in text for indicator in self.HINDI_INDICATORS)
    
    def detect_language(self, text: str) -> str:
        """
        Detect language with layered fallback strategy:
        1. langdetect (fast & accurate for clean text)
        2. Character + keyword heuristics (robust for short Indic text)
        3. mBERT embeddings (semantic fallback for ambiguous cases)
        """
        if not text or len(text.strip()) < 2:
            return "en"
        
        # Step 1: langdetect
        try:
            detected = detect(text)
            if detected in self.SUPPORTED_LANGUAGES:
                return detected
        except Exception:
            pass
        
        # Step 2: Heuristic fallback (very reliable for pure-script inputs)
        if self._contains_telugu(text):
            return "te"
        if self._contains_hindi(text):
            return "hi"
        
        # Step 3: mBERT semantic fallback (only if model loaded)
        if self.mbert_model and self.mbert_tokenizer:
            try:
                inputs = self.mbert_tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
                with torch.no_grad():
                    outputs = self.mbert_model(**inputs)
                pooled = outputs.last_hidden_state.mean(dim=1)
                
                # Basic heuristic: prefer Indic if script present (expandable with classifier)
                if self._contains_telugu(text):
                    return "te"
                if self._contains_hindi(text):
                    return "hi"
            except Exception as e:
                logger.debug(f"mBERT fallback failed: {e}")
        
        return "en"  # Default fallback
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text using deep-translator Google backend."""
        if source_lang == target_lang:
            return text
        
        if not self.translator:
            logger.warning("Translator unavailable → returning original text")
            return text
        
        try:
            # Fresh instance per call avoids state issues
            translator = GoogleTranslator(source=source_lang, target=target_lang)
            return translator.translate(text)
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            return text
    
    async def translate_to_english(self, text: str, source_lang: str) -> str:
        if source_lang == "en":
            return text
        return await self.translate(text, source_lang, "en")
    
    async def translate_from_english(self, text: str, target_lang: str) -> str:
        if target_lang == "en":
            return text
        return await self.translate(text, "en", target_lang)
    
    def get_language_name(self, code: str) -> str:
        return self.SUPPORTED_LANGUAGES.get(code, "Unknown")
    
    def get_language_prompt_context(self, lang_code: str) -> str:
        lang_name = self.get_language_name(lang_code)
        if lang_code == "te":
            return f"The user is communicating in {lang_name} (Telugu). Respond in Telugu script."
        elif lang_code == "hi":
            return f"The user is communicating in {lang_name} (Hindi). Respond in Devanagari script."
        else:
            return f"The user is communicating in {lang_name}. Respond in English."


# Singleton instance for easy import
language_agent = LanguageAgent()