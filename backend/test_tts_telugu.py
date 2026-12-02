from services.tts_service import tts_service
import os

def test_telugu_tts():
    print("Testing Telugu TTS...")
    
    # Test text with Telugu characters
    text = "రైతు బంధు పథకం తెలంగాణ ప్రభుత్వ ప్రధాన పథకం."
    print(f"Original: {text}")
    
    url = tts_service.generate_audio(text, "te")
    print(f"Generated URL: {url}")
    
    if url and os.path.exists(f".{url}"):
        print("✅ Telugu Audio Successfully Generated")
    else:
        print("❌ Telugu Audio Failed")

if __name__ == "__main__":
    test_telugu_tts()
