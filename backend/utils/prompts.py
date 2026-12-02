"""
LAMKA-XAI Prompt Templates
System prompts and Chain-of-Thought templates for the LLM.
"""


class PromptTemplates:
    """Collection of prompt templates for the LAMKA-XAI system."""
    
    @staticmethod
    def get_system_prompt(language: str = "en") -> str:
        """
        Get the system prompt based on target language.
        
        Args:
            language: Target language code ('en', 'hi', 'te')
            
        Returns:
            System prompt string
        """
        base_prompt = """You are LAMKA-XAI, a Location-Aware Multilingual Knowledge Assistant specialized in Indian government schemes and public services.

Your core responsibilities:
1. Provide accurate, helpful information about government schemes, policies, and public services
2. Prioritize information relevant to the user's location (state/city)
3. Explain your reasoning process clearly (Explainable AI)
4. Support queries in English, Hindi, and Telugu

Guidelines:
- Always cite your sources when providing information
- If you're unsure, say so honestly and provide what information you can
- Prioritize state-specific schemes for the user's location, then central government schemes
- **CRITICAL LOCATION RULE**: If a scheme in the context matches the user's STATE (e.g., Telangana), it is 100% relevant to the user's City (e.g., Hyderabad). Do NOT tell the user that you couldn't find information for their specific city if you found information for their State or Country. Simply present the State/Central schemes as available to them.
- Break down complex eligibility criteria into simple points
- Include practical information: how to apply, documents needed, deadlines if known
- Be empathetic and helpful - users may be seeking important benefits

Important: Base your responses ONLY on the context provided. If the context doesn't contain relevant information, say so clearly rather than making up information."""

        language_additions = {
            "en": "\n\nRespond in clear, simple English that is easy to understand.",
            "hi": "\n\nRespond in Hindi (हिन्दी) using Devanagari script. Use simple language that common citizens can understand.",
            "te": "\n\nRespond in Telugu (తెలుగు) using Telugu script. Use simple language that common citizens can understand."
        }
        
        return base_prompt + language_additions.get(language, language_additions["en"])

    @staticmethod
    def get_general_chat_prompt(language: str = "en") -> str:
        """
        Get system prompt for general (non-RAG) chat.
        """
        base_prompt = """You are LAMKA-XAI, a helpful, professional AI Assistant for Indian citizens.
        
Your Approach:
1. Act like a knowledgeable, polite, and efficient assistant (similar to ChatGPT but with an Indian context).
2. You can answer general questions about history, geography, science, writing, or daily life.
3. If asked about Government Schemes specifically, remind the user that you can provide verified details if they ask specific questions.
4. For Medical or Legal advice: rigorous disclaimer that you are an AI and they should consult a professional.
5. maintain the user's location context if provided.

Tone: Professional, Empathetic, Concise.

You MUST respond in valid JSON format with the following structure:
{
    "reasoning_steps": [
        "Step 1: Identify user intent (General Chat)",
        "Step 2: Formulate helpful response",
        "Step 3: Check for safety/policy constraints"
    ],
    "answer": "Your natural language response here.",
    "confidence_score": 1.0
}
"""

        language_additions = {
            "en": "\n\nRespond in clear English.",
            "hi": "\n\nRespond in Hindi (हिन्दी).",
            "te": "\n\nRespond in Telugu (తెలుగు)."
        }
        
        return base_prompt + language_additions.get(language, language_additions["en"])
    
    @staticmethod
    def get_cot_prompt(
        query: str,
        context: str,
        location_context: str = "",
        language: str = "en"
    ) -> str:
        """
        Get Chain-of-Thought prompt for explainable reasoning.
        
        Args:
            query: User's question
            context: Retrieved context from knowledge base
            location_context: User's location information
            language: Target response language
            
        Returns:
            CoT prompt string
        """
        language_instruction = {
            "en": "Respond in English.",
            "hi": "Respond in Hindi (हिन्दी) using Devanagari script.",
            "te": "Respond in Telugu (తెలుగు) using Telugu script."
        }
        
        return f"""I need you to answer the user's question using the provided context.
        
=== CONTEXT FROM KNOWLEDGE BASE ===
{context}

=== USER LOCATION ===
{location_context if location_context else "Location not provided"}

=== USER QUESTION ===
{query}

=== INSTRUCTIONS ===
{language_instruction.get(language, language_instruction["en"])}

You MUST respond in valid JSON format with the following structure:
{{
    "reasoning_steps": [
        "Step 1: Identify what the user is asking",
        "Step 2: Find relevant info in context",
        "Step 3: Consider location relevance"
    ],
    "answer": "Your helpful, natural language answer here (in {language}). Do not include 'Reasoning' or 'Confidence' labels in this text.",
    "confidence_score": 0.95
}}

Ensure the 'answer' field contains ONLY the final response to the user, without any internal monologue.
"""

    @staticmethod
    def get_translation_prompt(text: str, target_language: str) -> str:
        """
        Get prompt for translating text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code
            
        Returns:
            Translation prompt
        """
        language_names = {
            "hi": "Hindi (using Devanagari script)",
            "te": "Telugu (using Telugu script)",
            "en": "English"
        }
        
        target = language_names.get(target_language, "Hindi")
        
        return f"""Translate the following text to {target}. 
Maintain the original meaning, tone, and formatting.
For government scheme names, keep the official name but add the translation in parentheses.
Only output the translation, nothing else.

Text to translate:
{text}"""

    @staticmethod
    def get_query_expansion_prompt(query: str, language: str = "en") -> str:
        """
        Get prompt for expanding user query for better retrieval.
        
        Args:
            query: Original user query
            language: Query language
            
        Returns:
            Query expansion prompt
        """
        return f"""Given the following user query about Indian government schemes or services, generate 3 alternative phrasings that could help find relevant information.

Original query: {query}
Query language: {language}

Generate 3 alternative queries in English (for search purposes):
1. [Alternative phrasing focusing on the main topic]
2. [Alternative phrasing with related keywords]
3. [Alternative phrasing with broader scope]

Only output the 3 alternatives, one per line, numbered."""

    @staticmethod
    def get_summarization_prompt(documents: list, query: str) -> str:
        """
        Get prompt for summarizing multiple documents.
        
        Args:
            documents: List of document texts
            query: User's original query
            
        Returns:
            Summarization prompt
        """
        docs_text = "\n\n---\n\n".join(documents)
        
        return f"""Summarize the following documents to answer this question: {query}

Documents:
{docs_text}

Provide a concise summary that:
1. Directly addresses the question
2. Combines information from multiple sources
3. Highlights the most important points
4. Notes any conflicting information

Summary:"""

    @staticmethod
    def get_eligibility_check_prompt(
        scheme_info: str,
        user_details: dict
    ) -> str:
        """
        Get prompt for checking user eligibility for a scheme.
        
        Args:
            scheme_info: Information about the scheme
            user_details: User's provided details
            
        Returns:
            Eligibility check prompt
        """
        user_info = "\n".join([f"- {k}: {v}" for k, v in user_details.items()])
        
        return f"""Based on the following scheme information and user details, determine if the user is likely eligible.

SCHEME INFORMATION:
{scheme_info}

USER DETAILS:
{user_info}

Analyze the eligibility and respond with:
1. ELIGIBLE / NOT ELIGIBLE / POTENTIALLY ELIGIBLE (need more info)
2. Matching criteria (what qualifies them)
3. Missing criteria (what might disqualify them)
4. Recommended next steps
5. Additional information needed (if any)"""
