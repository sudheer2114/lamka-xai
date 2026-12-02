import os
import sys

# Add backend to path
sys.path.append(os.getcwd())

from config import settings
from agents.retrieval_agent import retrieval_agent

query = 'What schemes are available to me right now?'
results = retrieval_agent.search_with_location_filter(query, state='Telangana', n_results=5)
print('Results for query:', query)
for r in results:
    print(r.source_name, '|', r.metadata.get('state'))
