
import os
from gtts import gTTS
import logging
import uuid

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self, audio_dir="static/audio"):
        self.audio_dir = audio_dir
        # Ensure directory exists
        os.makedirs(self.audio_dir, exist_ok=True)
        
    def generate_audio(self, text: str, lang: str) -> str:
        """
        Generate TTS audio file for the given text and language.
        Returns the relative path to the generated file.
        """
        try:
            # Map standard language codes to gTTS codes
            # gTTS supports 'hi' (Hindi), 'te' (Telugu), 'en' (English)
            lang_map = {
                "hi": "hi",
                "te": "te", 
                "en": "en"
            }
            
            # Determine language code
            short_lang = lang.split('-')[0].lower()
            tts_lang = lang_map.get(short_lang, "en")
            
            # Clean text: Remove Markdown (*, #) and Emojis SAFELY
            # We must preserve Unicode for Hindi/Telugu
            clean_text = text.replace("*", "").replace("#", "").replace("[", "").replace("]", "")
            clean_text = clean_text.replace("(", "").replace(")", "")
            
            # Create unique filename based on text hash for caching
            import hashlib
            text_hash = hashlib.md5(f"{clean_text}_{tts_lang}".encode()).hexdigest()
            filename = f"tts_{text_hash}.mp3"
            filepath = os.path.join(self.audio_dir, filename)
            
            # Check if cached file exists
            if os.path.exists(filepath):
                logger.info(f"TTS Cache Hit for: {clean_text[:20]}...")
                return f"/static/audio/{filename}"
            
            # Generate audio if not cached (Use clean_text with unicode support)
            logger.info(f"Generating New TTS for: {clean_text[:30]}...")
            tts = gTTS(text=clean_text, lang=tts_lang, slow=False)
            tts.save(filepath)
            
            return f"/static/audio/{filename}"
            
        except Exception as e:
            logger.error(f"TTS Generation Error: {e}")
            return None

# Singleton
tts_service = TTSService()
