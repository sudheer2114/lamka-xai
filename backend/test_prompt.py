import os
import sys
import asyncio

sys.path.append(os.getcwd())

from config import settings
from agents.retrieval_agent import retrieval_agent
from agents.llm_agent import llm_agent
from models.schemas import LocationInfo

async def test():
    query = 'What schemes are available to me right now?'
    print('Searching documents...')
    sources = retrieval_agent.search_with_location_filter(query, state='Telangana', n_results=5)
    
    loc = LocationInfo(city='Hyderabad', state='Telangana', country='India')
    
    print('Generating LLM response...')
    response = await llm_agent.generate_response(
        query=query, 
        retrieved_sources=sources, 
        location=loc,
        include_cot=False
    )
    print('\n--- Answer ---')
    print(response['answer'])

asyncio.run(test())
