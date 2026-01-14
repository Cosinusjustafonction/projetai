"""
Vector Store Tool - Document Storage and Retrieval for RAG

Uses ChromaDB for local vector storage (easy setup, no external deps).
Supports document ingestion and semantic search.
"""

import os
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import uuid

# Use ChromaDB for local vector storage
try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

from tools.embedding_tool import EmbeddingTool, generate_embedding


class Document(BaseModel):
    """Document model for vector store."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SearchResult(BaseModel):
    """Search result model."""
    id: str
    text: str
    score: float
    metadata: Dict[str, Any]


class VectorStore:
    """
    Vector store for RAG document storage and retrieval.
    
    Uses ChromaDB for persistence.
    
    Example:
        >>> store = VectorStore("course_materials")
        >>> store.add_document("Neural networks are...", {"course": "ML"})
        >>> results = store.search("What is a neural network?", top_k=5)
    """
    
    def __init__(
        self,
        collection_name: str = "study_buddy_docs",
        persist_directory: str = "./vector_db"
    ):
        """
        Initialize vector store.
        
        Args:
            collection_name: Name of the collection
            persist_directory: Directory to persist the database
        """
        if not CHROMADB_AVAILABLE:
            raise ImportError("chromadb is required. Install with: pip install chromadb")
        
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.embedding_tool = EmbeddingTool()
        
        # Initialize ChromaDB
        os.makedirs(persist_directory, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_document(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        doc_id: Optional[str] = None
    ) -> str:
        """
        Add a single document to the store.
        
        Args:
            text: Document text
            metadata: Optional metadata (course, module, page, etc.)
            doc_id: Optional custom document ID
        
        Returns:
            Document ID
        """
        doc_id = doc_id or str(uuid.uuid4())
        embedding = self.embedding_tool.embed(text)
        
        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata or {}]
        )
        
        return doc_id
    
    def add_documents(
        self,
        documents: List[Document]
    ) -> List[str]:
        """
        Add multiple documents to the store.
        
        Args:
            documents: List of Document objects
        
        Returns:
            List of document IDs
        """
        if not documents:
            return []
        
        texts = [doc.text for doc in documents]
        embeddings = self.embedding_tool.embed_batch(texts)
        
        self.collection.add(
            ids=[doc.id for doc in documents],
            embeddings=embeddings,
            documents=texts,
            metadatas=[doc.metadata for doc in documents]
        )
        
        return [doc.id for doc in documents]
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None,
        score_threshold: float = 0.0
    ) -> List[SearchResult]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Optional metadata filter
            score_threshold: Minimum similarity score (0-1)
        
        Returns:
            List of SearchResult objects
        """
        query_embedding = self.embedding_tool.embed(query)
        
        # Build where filter
        where_filter = None
        if filter_metadata:
            # ChromaDB where clause format
            where_filter = {
                "$and": [
                    {key: {"$eq": value}} 
                    for key, value in filter_metadata.items()
                ]
            } if len(filter_metadata) > 1 else {
                list(filter_metadata.keys())[0]: {"$eq": list(filter_metadata.values())[0]}
            }
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter
        )
        
        search_results = []
        if results and results['ids'] and results['ids'][0]:
            for i, doc_id in enumerate(results['ids'][0]):
                # ChromaDB returns distances, convert to similarity score
                distance = results['distances'][0][i] if results['distances'] else 0
                score = 1 - distance  # Cosine distance to similarity
                
                if score >= score_threshold:
                    search_results.append(SearchResult(
                        id=doc_id,
                        text=results['documents'][0][i] if results['documents'] else "",
                        score=score,
                        metadata=results['metadatas'][0][i] if results['metadatas'] else {}
                    ))
        
        return search_results
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document by ID."""
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception:
            return False
    
    def delete_by_metadata(self, metadata: Dict[str, Any]) -> int:
        """Delete documents matching metadata."""
        # Get matching documents first
        results = self.collection.get(
            where={key: {"$eq": value} for key, value in metadata.items()}
        )
        
        if results and results['ids']:
            self.collection.delete(ids=results['ids'])
            return len(results['ids'])
        return 0
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics."""
        return {
            "collection_name": self.collection_name,
            "document_count": self.collection.count(),
            "persist_directory": self.persist_directory
        }
    
    def clear_collection(self) -> None:
        """Clear all documents from the collection."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )


class VectorSearchTool:
    """
    High-level search tool that wraps VectorStore.
    
    Used by RAGAgent for semantic search.
    """
    
    def __init__(self, collection_name: str = "study_buddy_docs"):
        self.store = VectorStore(collection_name=collection_name)
    
    def search(
        self,
        query_vector: List[float] = None,
        query_text: str = None,
        limit: int = 5,
        score_threshold: float = 0.1,  # Lowered from 0.5 - OpenAI embeddings have lower similarity scores
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant documents.
        
        Args:
            query_vector: Pre-computed query embedding (ignored, we re-embed)
            query_text: Query text to search
            limit: Max results
            score_threshold: Min similarity score
            filters: Metadata filters
        
        Returns:
            List of result dicts
        """
        if not query_text:
            raise ValueError("query_text is required")
        
        results = self.store.search(
            query=query_text,
            top_k=limit,
            filter_metadata=filters,
            score_threshold=score_threshold
        )
        
        return [
            {
                "id": r.id,
                "text": r.text,
                "score": r.score,
                "metadata": r.metadata
            }
            for r in results
        ]
