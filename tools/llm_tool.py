"""
LLM Tool - Multi-Provider Language Model Integration

Supports: Anthropic Claude, OpenAI GPT, Google Gemini
Automatically selects based on configuration or falls back.
"""

import os
from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class LLMResponse(BaseModel):
    """Standardized LLM response."""
    content: str
    model: str
    provider: str
    tokens_used: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class BaseLLMProvider(ABC):
    """Abstract base for LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> LLMResponse:
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        pass


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude provider."""
    
    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self._client = None
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    @property
    def client(self):
        if self._client is None and self.is_available():
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> LLMResponse:
        if not self.is_available():
            raise ValueError("Anthropic API key not configured")
        
        max_tokens = kwargs.get("max_tokens", 4096)
        temperature = kwargs.get("temperature", 0.7)
        
        messages = [{"role": "user", "content": prompt}]
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "You are a helpful educational assistant.",
            messages=messages
        )
        
        return LLMResponse(
            content=response.content[0].text,
            model=self.model,
            provider="anthropic",
            tokens_used=response.usage.input_tokens + response.usage.output_tokens,
            metadata={"stop_reason": response.stop_reason}
        )


class OpenAIProvider(BaseLLMProvider):
    """OpenAI GPT provider."""
    
    def __init__(self, model: str = "gpt-4o"):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = model
        self._client = None
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    @property
    def client(self):
        if self._client is None and self.is_available():
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
        return self._client
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> LLMResponse:
        if not self.is_available():
            raise ValueError("OpenAI API key not configured")
        
        max_tokens = kwargs.get("max_tokens", 4096)
        temperature = kwargs.get("temperature", 0.7)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return LLMResponse(
            content=response.choices[0].message.content,
            model=self.model,
            provider="openai",
            tokens_used=response.usage.total_tokens if response.usage else None,
            metadata={"finish_reason": response.choices[0].finish_reason}
        )


class GoogleProvider(BaseLLMProvider):
    """Google Gemini provider."""
    
    def __init__(self, model: str = "gemini-1.5-pro"):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.model = model
        self._client = None
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    @property
    def client(self):
        if self._client is None and self.is_available():
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._client = genai.GenerativeModel(self.model)
        return self._client
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> LLMResponse:
        if not self.is_available():
            raise ValueError("Google API key not configured")
        
        temperature = kwargs.get("temperature", 0.7)
        max_tokens = kwargs.get("max_tokens", 4096)
        
        # Combine system prompt with user prompt for Gemini
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        generation_config = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }
        
        response = self.client.generate_content(
            full_prompt,
            generation_config=generation_config
        )
        
        return LLMResponse(
            content=response.text,
            model=self.model,
            provider="google",
            tokens_used=None,  # Gemini doesn't always provide token counts
            metadata={}
        )


class LLMTool:
    """
    Multi-provider LLM tool with automatic fallback.
    
    Priority order: Anthropic → OpenAI → Google
    
    Example:
        >>> llm = LLMTool()
        >>> response = llm.generate("Explain neural networks")
        >>> print(response.content)
    """
    
    PROVIDER_PRIORITY = ["anthropic", "openai", "google"]
    
    def __init__(
        self,
        preferred_provider: Optional[str] = None,
        model: Optional[str] = None
    ):
        """
        Initialize LLM tool.
        
        Args:
            preferred_provider: Force a specific provider (anthropic/openai/google)
            model: Specific model to use (overrides default)
        """
        self.preferred_provider = preferred_provider
        self.model = model
        
        # Initialize all providers
        self.providers: Dict[str, BaseLLMProvider] = {
            "anthropic": AnthropicProvider(model=model or "claude-sonnet-4-20250514"),
            "openai": OpenAIProvider(model=model or "gpt-4o"),
            "google": GoogleProvider(model=model or "gemini-1.5-pro"),
        }
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers."""
        return [name for name, provider in self.providers.items() if provider.is_available()]
    
    def _get_provider(self) -> BaseLLMProvider:
        """Get the best available provider."""
        # If preferred provider is set and available, use it
        if self.preferred_provider:
            provider = self.providers.get(self.preferred_provider)
            if provider and provider.is_available():
                return provider
            raise ValueError(f"Preferred provider '{self.preferred_provider}' is not available")
        
        # Otherwise, use priority order
        for provider_name in self.PROVIDER_PRIORITY:
            provider = self.providers.get(provider_name)
            if provider and provider.is_available():
                return provider
        
        raise ValueError("No LLM provider is available. Please set API keys for at least one provider.")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        **kwargs
    ) -> LLMResponse:
        """
        Generate response using best available LLM.
        
        Args:
            prompt: User prompt
            system_prompt: System/context prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)
            **kwargs: Additional provider-specific options
        
        Returns:
            LLMResponse with content and metadata
        """
        provider = self._get_provider()
        return provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs
        )
    
    def generate_with_provider(
        self,
        provider_name: str,
        prompt: str,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate using a specific provider."""
        provider = self.providers.get(provider_name)
        if not provider:
            raise ValueError(f"Unknown provider: {provider_name}")
        if not provider.is_available():
            raise ValueError(f"Provider '{provider_name}' is not available")
        return provider.generate(prompt, system_prompt, **kwargs)


# Specialized tool for code generation
class CodeLLMTool(LLMTool):
    """LLM tool optimized for code generation."""
    
    CODE_SYSTEM_PROMPT = """You are an expert programming assistant. 
    Provide clear, well-commented code with explanations.
    Follow best practices and include error handling.
    Format code using markdown code blocks with language identifiers."""
    
    def generate_code(
        self,
        prompt: str,
        language: str = "python",
        **kwargs
    ) -> LLMResponse:
        """Generate code with language-specific context."""
        full_prompt = f"Language: {language}\n\n{prompt}"
        return self.generate(
            prompt=full_prompt,
            system_prompt=self.CODE_SYSTEM_PROMPT,
            temperature=0.3,  # Lower temperature for code
            **kwargs
        )
