"""
Embedding Tool - Multi-Provider Text Embedding Generation

Supports: OpenAI, Google, and local sentence-transformers
Used for RAG vector search.
"""

import os
from typing import List, Optional
from abc import ABC, abstractmethod
from dotenv import load_dotenv
import numpy as np

load_dotenv()


class BaseEmbeddingProvider(ABC):
    """Abstract base for embedding providers."""
    
    @abstractmethod
    def embed(self, texts: List[str]) -> List[List[float]]:
        pass
    
    @abstractmethod
    def embed_single(self, text: str) -> List[float]:
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        pass
    
    @property
    @abstractmethod
    def dimension(self) -> int:
        pass


class OpenAIEmbeddingProvider(BaseEmbeddingProvider):
    """OpenAI embeddings provider."""
    
    def __init__(self, model: str = "text-embedding-3-small"):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = model
        self._client = None
        self._dimension = 1536  # text-embedding-3-small dimension
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    @property
    def client(self):
        if self._client is None and self.is_available():
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
        return self._client
    
    @property
    def dimension(self) -> int:
        return self._dimension
    
    def embed(self, texts: List[str]) -> List[List[float]]:
        if not self.is_available():
            raise ValueError("OpenAI API key not configured")
        
        response = self.client.embeddings.create(
            model=self.model,
            input=texts
        )
        return [item.embedding for item in response.data]
    
    def embed_single(self, text: str) -> List[float]:
        return self.embed([text])[0]


class GoogleEmbeddingProvider(BaseEmbeddingProvider):
    """Google embeddings provider."""
    
    def __init__(self, model: str = "models/embedding-001"):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.model = model
        self._dimension = 768
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    @property
    def dimension(self) -> int:
        return self._dimension
    
    def embed(self, texts: List[str]) -> List[List[float]]:
        if not self.is_available():
            raise ValueError("Google API key not configured")
        
        import google.generativeai as genai
        genai.configure(api_key=self.api_key)
        
        embeddings = []
        for text in texts:
            result = genai.embed_content(
                model=self.model,
                content=text,
                task_type="retrieval_document"
            )
            embeddings.append(result['embedding'])
        return embeddings
    
    def embed_single(self, text: str) -> List[float]:
        return self.embed([text])[0]


class LocalEmbeddingProvider(BaseEmbeddingProvider):
    """Local sentence-transformers embeddings provider."""
    
    def __init__(self, model: str = "all-MiniLM-L6-v2"):
        self.model_name = model
        self._model = None
        self._dimension = 384  # all-MiniLM-L6-v2 dimension
    
    def is_available(self) -> bool:
        try:
            from sentence_transformers import SentenceTransformer
            return True
        except ImportError:
            return False
    
    @property
    def model(self):
        if self._model is None and self.is_available():
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model
    
    @property
    def dimension(self) -> int:
        return self._dimension
    
    def embed(self, texts: List[str]) -> List[List[float]]:
        if not self.is_available():
            raise ValueError("sentence-transformers not installed")
        
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()
    
    def embed_single(self, text: str) -> List[float]:
        return self.embed([text])[0]


class EmbeddingTool:
    """
    Multi-provider embedding tool with automatic fallback.
    
    Priority order: OpenAI → Google → Local
    
    Example:
        >>> embedder = EmbeddingTool()
        >>> vector = embedder.embed("What is machine learning?")
        >>> print(f"Vector dimension: {len(vector)}")
    """
    
    PROVIDER_PRIORITY = ["openai", "google", "local"]
    
    def __init__(self, preferred_provider: Optional[str] = None):
        """
        Initialize embedding tool.
        
        Args:
            preferred_provider: Force a specific provider
        """
        self.preferred_provider = preferred_provider
        
        self.providers = {
            "openai": OpenAIEmbeddingProvider(),
            "google": GoogleEmbeddingProvider(),
            "local": LocalEmbeddingProvider(),
        }
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers."""
        return [name for name, provider in self.providers.items() if provider.is_available()]
    
    def _get_provider(self) -> BaseEmbeddingProvider:
        """Get the best available provider."""
        if self.preferred_provider:
            provider = self.providers.get(self.preferred_provider)
            if provider and provider.is_available():
                return provider
            raise ValueError(f"Preferred provider '{self.preferred_provider}' is not available")
        
        for provider_name in self.PROVIDER_PRIORITY:
            provider = self.providers.get(provider_name)
            if provider and provider.is_available():
                return provider
        
        raise ValueError("No embedding provider is available")
    
    def embed(self, text: str) -> List[float]:
        """Embed a single text."""
        provider = self._get_provider()
        return provider.embed_single(text)
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple texts."""
        provider = self._get_provider()
        return provider.embed(texts)
    
    @property
    def dimension(self) -> int:
        """Get embedding dimension of current provider."""
        return self._get_provider().dimension


# Convenience function
def generate_embedding(text: str) -> List[float]:
    """Generate embedding for text using best available provider."""
    tool = EmbeddingTool()
    return tool.embed(text)
