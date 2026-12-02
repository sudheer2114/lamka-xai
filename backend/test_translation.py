import asyncio
from agents.language_agent import language_agent

async def test():
    text = "రైతు బంధు అంటే ఏమిటి?"
    translated = await language_agent.translate(text, "te", "en")
    print("Original:", text)
    print("Translated:", translated)

    back = await language_agent.translate(translated, "en", "te")
    print("Back to Telugu:", back)

asyncio.run(test())