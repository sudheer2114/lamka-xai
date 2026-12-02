"""
LAMKA-XAI Retrieval Agent
Handles RAG (Retrieval Augmented Generation) using ChromaDB.
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import logging
import os

from config import settings
from models.schemas import RetrievedSource

logger = logging.getLogger(__name__)


class RetrievalAgent:
    """
    Agent responsible for:
    1. Managing vector database (ChromaDB)
    2. Embedding documents and queries
    3. Semantic search for relevant context
    """
    
    def __init__(self):
        self.embedding_model = None
        self.chroma_client = None
        self.collection = None
        self._initialize()
    
    def _initialize(self):
        """Initialize embedding model and vector database."""
        try:
            # Initialize multilingual embedding model
            logger.info(f"Loading embedding model: {settings.embedding_model}")
            self.embedding_model = SentenceTransformer(settings.embedding_model)
            logger.info("Embedding model loaded successfully")
            
            # Initialize ChromaDB
            persist_dir = settings.chroma_persist_directory
            os.makedirs(persist_dir, exist_ok=True)
            
            self.chroma_client = chromadb.PersistentClient(
                path=persist_dir,
                settings=ChromaSettings(anonymized_telemetry=False)
            )
            
            # Get or create collection
            self.collection = self.chroma_client.get_or_create_collection(
                name=settings.collection_name,
                metadata={"description": "Government schemes knowledge base"}
            )
            
            logger.info(f"ChromaDB initialized. Collection '{settings.collection_name}' has {self.collection.count()} documents")
            
        except Exception as e:
            logger.error(f"Failed to initialize retrieval agent: {e}")
            raise
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        embedding = self.embedding_model.encode(text)
        return embedding.tolist()
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        embeddings = self.embedding_model.encode(texts)
        return embeddings.tolist()
    
    def add_documents(
        self, 
        documents: List[str], 
        metadatas: List[Dict[str, Any]], 
        ids: List[str]
    ):
        """
        Add documents to the vector database.
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dicts for each document
            ids: List of unique IDs for each document
        """
        try:
            embeddings = self.embed_texts(documents)
            
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(documents)} documents to collection")
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise
    
    def search(
        self, 
        query: str, 
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[RetrievedSource]:
        """
        Search for relevant documents.
        
        Args:
            query: Search query
            n_results: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns:
            List of RetrievedSource objects
        """
        try:
            query_embedding = self.embed_text(query)
            
            search_params = {
                "query_embeddings": [query_embedding],
                "n_results": n_results
            }
            
            if filter_metadata:
                search_params["where"] = filter_metadata
            
            results = self.collection.query(**search_params)
            
            sources = []
            if results and results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    # Calculate relevance score (ChromaDB returns distances, convert to similarity)
                    distance = results["distances"][0][i] if results["distances"] else 0
                    similarity = 1 / (1 + distance)  # Convert distance to similarity score
                    
                    metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                    
                    sources.append(RetrievedSource(
                        content=doc,
                        source_name=metadata.get("scheme_name", "Unknown Source"),
                        relevance_score=round(similarity, 3),
                        metadata=metadata
                    ))
            
            logger.info(f"Found {len(sources)} relevant documents for query")
            return sources
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def search_with_location_filter(
        self,
        query: str,
        state: Optional[str] = None,
        city: Optional[str] = None,
        n_results: int = 5
    ) -> List[RetrievedSource]:
        """
        Search with location-based filtering.
        To guarantee state/city schemes are included despite semantic similarity scores,
        we do separate queries for city, state and central schemes.
        """
        if not state and not city:
            return self.search(query, n_results=n_results)
            
        city_results = []
        if city:
            city_results = self.search(
                query, 
                n_results=n_results, 
                filter_metadata={"city": city}
            )

        state_results = []
        if state:
            state_results = self.search(
                query, 
                n_results=n_results, 
                filter_metadata={"state": state}
            )
        
        central_results = self.search(
            query, 
            n_results=n_results, 
            filter_metadata={"state": "Central"}
        )
        
        # Combine them, prioritizing city > state > central
        combined = []
        
        # Add city and state results first
        combined.extend(city_results)
        combined.extend(state_results)
        
        # Fill the rest with central results up to n_results
        for res in central_results:
            if len(combined) >= n_results:
                break
            combined.append(res)
            
        # Deduplicate copies of same scheme
        seen_schemes = set()
        deduped = []
        for r in combined:
            if r.source_name not in seen_schemes:
                seen_schemes.add(r.source_name)
                deduped.append(r)
                
        return deduped[:n_results]
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector database."""
        return {
            "collection_name": settings.collection_name,
            "document_count": self.collection.count(),
            "embedding_model": settings.embedding_model
        }
    
    def clear_collection(self):
        """Clear all documents from the collection (use with caution)."""
        try:
            self.chroma_client.delete_collection(settings.collection_name)
            self.collection = self.chroma_client.create_collection(
                name=settings.collection_name,
                metadata={"description": "Government schemes knowledge base"}
            )
            logger.info("Collection cleared and recreated")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")
            raise


# Singleton instance
retrieval_agent = RetrievalAgent()
