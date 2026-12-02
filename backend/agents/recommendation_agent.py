from groq import Groq
import json
import os
from typing import List, Dict, Any
from services.db_service_sql import sql_db_service

class RecommendationAgent:
    def __init__(self):
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        # self.schemes = load_schemes() # Removed sync load

    async def recommend_schemes(self, user_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Analyzes user profile against all schemes using LLM to find matches.
        """
        # Fetch schemes from SQL DB
        schemes = await sql_db_service.get_all_schemes()
        
        # Construct a prompt with user profile and scheme summaries
        # Optimization: We can't send ALL schemes detailed text if it's too long, 
        # so we'll send a summarized version (ID, Name, Brief Eligibility).
        
        schemes_context = []
        for s in schemes:
            # s is a dict from sql_db_service.get_all_schemes()
            eligibility_text = ""
            if isinstance(s.get("eligibility_criteria"), list):
                eligibility_text = "; ".join(s["eligibility_criteria"])
            
            schemes_context.append({
                "id": s["id"],
                "name": s["scheme_name"],
                "state": s["state"],
                "eligibility_summary": eligibility_text
            })

        system_prompt = """You are an expert government scheme consultant. 
        Your task is to evaluate a user's profile against a list of government schemes and identify which ones they are eligible for.
        
        Rules:
        1. Be strict about eligibility (e.g., if scheme is for 'Farmers', a 'Student' is not eligible unless they are also a farmer).
        2. Match State criteria exactly. 'Central' schemes apply to everyone.
        3. Explain WHY they are eligible in 1 short sentence.
        4. Return ONLY a valid JSON array of objects. No markdown, no conversational text.
        
        Output Format:
        [
            {
                "scheme_id": "scheme_id_here",
                "reason": "You are a farmer in Telangana, which matches the core criteria."
            }
        ]
        """

        user_context_str = json.dumps(user_profile, indent=2)
        schemes_context_str = json.dumps(schemes_context, indent=2)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"User Profile:\n{user_context_str}\n\nAvailable Schemes:\n{schemes_context_str}"}
        ]

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                temperature=0.1,
                max_tokens=2048,
                response_format={"type": "json_object"}
            )
            
            response_content = completion.choices[0].message.content
            # The model might wrap the array in an object like {"schemes": [...]}, handle that
            try:
                parsed_response = json.loads(response_content)
                if isinstance(parsed_response, dict):
                    # Look for likely keys
                    for key in ['schemes', 'matches', 'recommendations']:
                        if key in parsed_response and isinstance(parsed_response[key], list):
                            return parsed_response[key]
                    # If no known key, maybe the stored object is just the list inside a wrapper we didn't expect?
                    # Or maybe the model failed to follow "Array" instruction and gave an object.
                    # For safety, let's assume if it's a dict, we failed to get a list unless we find one.
                    return [] 
                elif isinstance(parsed_response, list):
                    return parsed_response
                return []
            except json.JSONDecodeError:
                print(f"Error parsing recommendations JSON: {response_content}")
                return []

        except Exception as e:
            print(f"Error in recommendation agent: {e}")
            return []
