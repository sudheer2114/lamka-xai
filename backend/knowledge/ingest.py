"""
LAMKA-XAI Knowledge Ingestion Pipeline
Ingests government schemes data into ChromaDB vector store.
"""
import logging
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge.schemes_data import GOVERNMENT_SCHEMES
from agents.retrieval_agent import retrieval_agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def prepare_documents(schemes: list) -> tuple:
    """
    Prepare scheme data for ingestion into vector store.
    Creates multiple document chunks per scheme for better retrieval.
    
    Returns:
        Tuple of (documents, metadatas, ids)
    """
    documents = []
    metadatas = []
    ids = []
    
    for scheme in schemes:
        scheme_id = scheme.id
        base_metadata = {
            "scheme_name": scheme.name,
            "state": scheme.state,
            "category": scheme.category,
            "official_link": scheme.official_link or ""
        }
        
        # Chunk 1: Overview (name + description)
        overview_text = f"""Scheme: {scheme.name}
State: {scheme.state}
Category: {scheme.category}
Description: {scheme.description}"""
        
        documents.append(overview_text)
        metadatas.append({**base_metadata, "chunk_type": "overview"})
        ids.append(f"{scheme_id}_overview")
        
        # Chunk 2: Eligibility
        eligibility_text = f"""Scheme: {scheme.name}
Eligibility Criteria:
{chr(10).join('• ' + e for e in scheme.eligibility)}"""
        
        documents.append(eligibility_text)
        metadatas.append({**base_metadata, "chunk_type": "eligibility"})
        ids.append(f"{scheme_id}_eligibility")
        
        # Chunk 3: Benefits
        benefits_text = f"""Scheme: {scheme.name}
Benefits:
{chr(10).join('• ' + b for b in scheme.benefits)}"""
        
        documents.append(benefits_text)
        metadatas.append({**base_metadata, "chunk_type": "benefits"})
        ids.append(f"{scheme_id}_benefits")
        
        # Chunk 4: How to Apply + Documents
        apply_text = f"""Scheme: {scheme.name}
How to Apply:
{scheme.how_to_apply}

Documents Required:
{chr(10).join('• ' + d for d in scheme.documents_required)}"""
        
        documents.append(apply_text)
        metadatas.append({**base_metadata, "chunk_type": "application"})
        ids.append(f"{scheme_id}_application")
        
        # Chunk 5: Full scheme for comprehensive queries
        full_text = f"""Complete Information for {scheme.name}

State: {scheme.state}
Category: {scheme.category}

Description:
{scheme.description}

Eligibility:
{chr(10).join('• ' + e for e in scheme.eligibility)}

Benefits:
{chr(10).join('• ' + b for b in scheme.benefits)}

How to Apply:
{scheme.how_to_apply}

Documents Required:
{chr(10).join('• ' + d for d in scheme.documents_required)}

Official Website: {scheme.official_link or "N/A"}"""
        
        documents.append(full_text)
        metadatas.append({**base_metadata, "chunk_type": "complete"})
        ids.append(f"{scheme_id}_complete")
    
    return documents, metadatas, ids


def ingest_schemes():
    """Main function to ingest all schemes into vector store."""
    logger.info("Starting knowledge ingestion...")
    
    # Prepare documents
    documents, metadatas, ids = prepare_documents(GOVERNMENT_SCHEMES)
    logger.info(f"Prepared {len(documents)} document chunks from {len(GOVERNMENT_SCHEMES)} schemes")
    
    # Clear existing data (optional - comment out to append)
    try:
        current_count = retrieval_agent.collection.count()
        if current_count > 0:
            logger.info(f"Clearing {current_count} existing documents...")
            retrieval_agent.clear_collection()
    except Exception as e:
        logger.warning(f"Could not clear collection: {e}")
    
    # Ingest documents
    logger.info("Ingesting documents into vector store...")
    retrieval_agent.add_documents(documents, metadatas, ids)
    
    # Verify ingestion
    stats = retrieval_agent.get_collection_stats()
    logger.info(f"Ingestion complete. Collection stats: {stats}")
    
    return stats


def test_retrieval():
    """Test the retrieval with sample queries."""
    test_queries = [
        "What is Rythu Bandhu scheme in Telangana?",
        "How much money do farmers get under PM Kisan?",
        "What are the benefits of Ayushman Bharat?",
        "రైతు బంధు పథకం అర్హత ఏమిటి?",  # Telugu query
        "प्रधानमंत्री आवास योजना के लिए कौन पात्र है?"  # Hindi query
    ]
    
    logger.info("\n=== Testing Retrieval ===")
    
    for query in test_queries:
        logger.info(f"\nQuery: {query}")
        results = retrieval_agent.search(query, n_results=2)
        
        for i, result in enumerate(results, 1):
            logger.info(f"  Result {i}: {result.source_name} (Score: {result.relevance_score})")
            logger.info(f"    Preview: {result.content[:100]}...")


if __name__ == "__main__":
    # Run ingestion
    stats = ingest_schemes()
    print(f"\n✅ Ingestion complete: {stats['document_count']} documents indexed")
    
    # Run tests
    test_retrieval()
