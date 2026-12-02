"""
LAMKA-XAI Vector Store Utilities
Additional utilities for managing the ChromaDB vector store.
"""
import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """
    Manager class for vector store operations like backup, restore, and statistics.
    """
    
    def __init__(self, retrieval_agent):
        self.retrieval_agent = retrieval_agent
    
    def get_all_documents(self) -> Dict[str, Any]:
        """Retrieve all documents from the collection."""
        collection = self.retrieval_agent.collection
        
        # Get all documents
        results = collection.get(
            include=["documents", "metadatas"]
        )
        
        return results
    
    def backup_to_json(self, filepath: str):
        """
        Backup vector store documents to JSON file.
        Note: This backs up documents and metadata, not embeddings.
        """
        try:
            data = self.get_all_documents()
            
            backup = {
                "timestamp": datetime.now().isoformat(),
                "collection_name": self.retrieval_agent.collection.name,
                "document_count": len(data["ids"]),
                "documents": []
            }
            
            for i in range(len(data["ids"])):
                backup["documents"].append({
                    "id": data["ids"][i],
                    "document": data["documents"][i] if data["documents"] else None,
                    "metadata": data["metadatas"][i] if data["metadatas"] else None
                })
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(backup, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Backup saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False
    
    def restore_from_json(self, filepath: str):
        """
        Restore documents from JSON backup.
        Will re-embed all documents.
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                backup = json.load(f)
            
            documents = []
            metadatas = []
            ids = []
            
            for doc in backup["documents"]:
                if doc["document"]:
                    documents.append(doc["document"])
                    metadatas.append(doc["metadata"] or {})
                    ids.append(doc["id"])
            
            # Clear and re-add
            self.retrieval_agent.clear_collection()
            self.retrieval_agent.add_documents(documents, metadatas, ids)
            
            logger.info(f"Restored {len(documents)} documents from backup")
            return True
            
        except Exception as e:
            logger.error(f"Restore failed: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get detailed statistics about the vector store."""
        data = self.get_all_documents()
        
        if not data["metadatas"]:
            return {"document_count": 0, "states": {}, "categories": {}}
        
        # Count by state
        states = {}
        categories = {}
        schemes = set()
        
        for metadata in data["metadatas"]:
            state = metadata.get("state", "Unknown")
            category = metadata.get("category", "Unknown")
            scheme = metadata.get("scheme_name", "Unknown")
            
            states[state] = states.get(state, 0) + 1
            categories[category] = categories.get(category, 0) + 1
            schemes.add(scheme)
        
        return {
            "document_count": len(data["ids"]),
            "unique_schemes": len(schemes),
            "documents_by_state": states,
            "documents_by_category": categories
        }
    
    def search_by_metadata(
        self,
        state: Optional[str] = None,
        category: Optional[str] = None,
        chunk_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search documents by metadata filters.
        """
        collection = self.retrieval_agent.collection
        
        # Build where filter
        where_clauses = []
        if state:
            where_clauses.append({"state": state})
        if category:
            where_clauses.append({"category": category})
        if chunk_type:
            where_clauses.append({"chunk_type": chunk_type})
        
        where_filter = None
        if len(where_clauses) == 1:
            where_filter = where_clauses[0]
        elif len(where_clauses) > 1:
            where_filter = {"$and": where_clauses}
        
        results = collection.get(
            where=where_filter,
            limit=limit,
            include=["documents", "metadatas"]
        )
        
        documents = []
        for i in range(len(results["ids"])):
            documents.append({
                "id": results["ids"][i],
                "content": results["documents"][i] if results["documents"] else None,
                "metadata": results["metadatas"][i] if results["metadatas"] else None
            })
        
        return documents
    
    def delete_by_scheme(self, scheme_id: str):
        """Delete all documents for a specific scheme."""
        collection = self.retrieval_agent.collection
        
        # Find all IDs for this scheme
        ids_to_delete = [
            f"{scheme_id}_overview",
            f"{scheme_id}_eligibility",
            f"{scheme_id}_benefits",
            f"{scheme_id}_application",
            f"{scheme_id}_complete"
        ]
        
        try:
            collection.delete(ids=ids_to_delete)
            logger.info(f"Deleted documents for scheme: {scheme_id}")
            return True
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            return False
