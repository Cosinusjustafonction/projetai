"""
RAG Agent - Retrieval-Augmented Generation Agent

This agent performs semantic search over course content using ChromaDB vector database.
It retrieves relevant chunks of text based on user queries to enable RAG workflows.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import sys
import os
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.vector_store import VectorStore
from tools.embedding_tool import EmbeddingTool

logger = logging.getLogger(__name__)


class RAGInput(BaseModel):
    """Input model for RAG Agent."""
    query: str = Field(..., description="User query to search for")
    course_id: Optional[str] = Field(default=None, description="Filter by course ID")
    course_name: Optional[str] = Field(default=None, description="Filter by course name")
    top_k: int = Field(default=5, description="Number of chunks to retrieve")
    score_threshold: float = Field(default=0.1, description="Minimum similarity score")


class RAGOutput(BaseModel):
    """Output model for RAG Agent."""
    query: str = Field(..., description="Original query")
    chunks: List[Dict[str, Any]] = Field(..., description="Retrieved text chunks")
    combined_text: str = Field(..., description="All chunks combined into one text")
    num_chunks: int = Field(..., description="Number of chunks retrieved")


class RAGAgent:
    """
    RAG Agent for semantic search over course content.

    Uses ChromaDB vector database to find relevant course material chunks
    based on semantic similarity to the user's query.

    Example:
        >>> agent = RAGAgent()
        >>> result = agent.search(
        ...     query="What is serverless computing?",
        ...     course_name="Cloud Computing",
        ...     top_k=5
        ... )
        >>> print(result.combined_text)
    """

    def __init__(self, collection_name: str = "study_buddy_docs"):
        """
        Initialize RAG Agent.

        Args:
            collection_name: Name of the vector store collection
        """
        self.vector_store = VectorStore(collection_name=collection_name)
        self.embedding_tool = EmbeddingTool()
        logger.info("RAGAgent initialized with ChromaDB VectorStore")

    def search(
        self,
        query: str,
        course_id: Optional[str] = None,
        course_name: Optional[str] = None,
        top_k: int = 5,
        score_threshold: float = 0.1  # Lowered from 0.3 - OpenAI embeddings have lower similarity scores
    ) -> RAGOutput:
        """
        Execute semantic search to retrieve relevant course content.

        Args:
            query: User's search query
            course_id: Optional course ID filter
            course_name: Optional course name filter
            top_k: Number of chunks to retrieve (default: 5)
            score_threshold: Minimum similarity score 0-1 (default: 0.1)

        Returns:
            RAGOutput with retrieved chunks

        Example:
            >>> agent = RAGAgent()
            >>> result = agent.search("explain neural networks", top_k=3)
            >>> print(f"Found {result.num_chunks} relevant chunks")
        """
        try:
            logger.info(f"RAG search: query='{query[:50]}...' top_k={top_k}")

            # Build filters
            filter_metadata = {}
            if course_id:
                filter_metadata["course_id"] = course_id
            if course_name:
                filter_metadata["course_name"] = course_name

            # Search vector store
            results = self.vector_store.search(
                query=query,
                top_k=top_k,
                filter_metadata=filter_metadata if filter_metadata else None,
                score_threshold=score_threshold
            )

            logger.info(f"Retrieved {len(results)} chunks from vector store")

            # Process results
            chunks = []
            for result in results:
                chunks.append({
                    "id": result.id,
                    "text": result.text,
                    "score": result.score,
                    "metadata": result.metadata,
                    "course_id": result.metadata.get("course_id", ""),
                    "course_name": result.metadata.get("course_name", ""),
                    "page": result.metadata.get("page_number", "")
                })

            # Combine all chunk texts
            combined_text = "\n\n".join([chunk["text"] for chunk in chunks])

            return RAGOutput(
                query=query,
                chunks=chunks,
                combined_text=combined_text,
                num_chunks=len(chunks)
            )

        except Exception as e:
            logger.error(f"RAGAgent error: {str(e)}")
            return RAGOutput(
                query=query,
                chunks=[],
                combined_text="",
                num_chunks=0
            )

    def get_context(
        self,
        query: str,
        course_id: Optional[str] = None,
        course_name: Optional[str] = None,
        top_k: int = 5
    ) -> str:
        """
        Get combined context text for a query.
        
        Convenience method that returns just the combined text.
        """
        result = self.search(
            query=query,
            course_id=course_id,
            course_name=course_name,
            top_k=top_k
        )
        return result.combined_text


if __name__ == "__main__":
    # Test RAGAgent
    print("RAGAgent - Testing")
    print("=" * 70)

    try:
        agent = RAGAgent()
        print("✓ RAGAgent initialized successfully")

        # Test search
        print("\n--- Test: Search for 'machine learning' ---")
        result = agent.search(
            query="What is machine learning?",
            top_k=3
        )

        print(f"✓ Search completed")
        print(f"  - Query: {result.query}")
        print(f"  - Chunks found: {result.num_chunks}")

        if result.num_chunks > 0:
            print(f"\n  First chunk preview:")
            first_chunk = result.chunks[0]
            print(f"  - Score: {first_chunk['score']:.3f}")
            print(f"  - Text: {first_chunk['text'][:200]}...")

    except Exception as e:
        print(f"✗ Test failed: {str(e)}")

    print("\n" + "=" * 70)
