"""
Vision Agent - Specialized agent for handling image analysis.
Uses Groq's multimodal Llama Vision capabilities.
"""
from typing import Dict, Any, List
import logging
from config import settings
from groq import AsyncGroq

logger = logging.getLogger(__name__)

class VisionAgent:
    def __init__(self):
        self.groq_client = AsyncGroq(api_key=settings.groq_api_key)
        self.vision_model = "llama-3.2-11b-vision-preview" # Groq's current vision model
    
    async def process_image(self, query: str, image_base64: str) -> Dict[str, Any]:
        """
        Send the image and the user's query to the Groq Vision LLM.
        """
        logger.info("VisionAgent: Processing multimodal query to Llama Vision...")
        
        reasoning_steps = [
            "Step 1: Identified image attachment",
            f"Step 2: Sending image and query ('{query}') to {self.vision_model} Vision Model",
            "Step 3: Analyzing visual features and relating to knowledge base"
        ]
        
        # Format the vision request according to the Groq API docs
        # Note: image_base64 must include the 'data:image/jpeg;base64,' prefix
        # We assume the frontend passes the Data URL directly for simplicity, or we check for it.
        
        # The frontend FileReader.readAsDataURL() already provides the 'data:image/[type];base64,' prefix.
        # However, to ensure maximum compatibility with the Groq API format: 
        image_url = image_base64
        if not image_url.startswith("data:"):
            # Fallback if just raw base64 string was sent
            image_url = f"data:image/jpeg;base64,{image_url}"

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text", 
                        "text": f"You are an expert AI assistant. Analyze this image and answer the user's question: '{query}'. Provide a clear, structured response."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }
        ]
        
        try:
            response = await self.groq_client.chat.completions.create(
                model=self.vision_model,
                messages=messages,
                temperature=0.4,
                max_tokens=1024,
            )
            answer = response.choices[0].message.content
            reasoning_steps.append("Step 4: Image analysis complete. Formatting answer.")
        except Exception as e:
            logger.error(f"Vision API Error: {e}")
            answer = "I'm sorry, I encountered an error while trying to analyze that image. Please ensure it's a valid format and try again."
            reasoning_steps.append("Step 4: Error occurred during image analysis.")

        return {
            "answer": answer,
            "reasoning_steps": reasoning_steps
        }

# Singleton
vision_agent = VisionAgent()
