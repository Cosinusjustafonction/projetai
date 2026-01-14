"""
Tools Package - AI and RAG utilities

This package provides:
- LLMTool: Multi-provider LLM integration (Anthropic, OpenAI, Google)
- EmbeddingTool: Multi-provider text embeddings
- VectorStore: Document storage and retrieval for RAG
- PDFIngestionTool: PDF parsing and indexing
"""

from tools.llm_tool import LLMTool, CodeLLMTool, LLMResponse
from tools.embedding_tool import EmbeddingTool, generate_embedding
from tools.vector_store import VectorStore, VectorSearchTool, Document, SearchResult
from tools.pdf_ingestion import PDFIngestionTool, ingest_uploaded_pdf, PDFIngestionResult

__all__ = [
    # LLM
    "LLMTool",
    "CodeLLMTool", 
    "LLMResponse",
    # Embeddings
    "EmbeddingTool",
    "generate_embedding",
    # Vector Store
    "VectorStore",
    "VectorSearchTool",
    "Document",
    "SearchResult",
    # PDF Ingestion
    "PDFIngestionTool",
    "ingest_uploaded_pdf",
    "PDFIngestionResult",
]
