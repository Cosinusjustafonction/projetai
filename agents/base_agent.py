"""
Base Agent Class - Foundation for all Study Buddy agents

This module provides the abstract base class that all agents inherit from.
It defines the common interface and shared functionality.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional, Dict
from pydantic import BaseModel, Field
from datetime import datetime
import sys
import os
import logging

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Try to import custom logger, fall back to standard logging
try:
    from utils.logger import get_logger
except ImportError:
    def get_logger(name: str) -> logging.Logger:
        """Fallback logger factory."""
        logger = logging.getLogger(name)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger

logger = get_logger(__name__)


class AgentResponse(BaseModel):
    """
    Standardized response format for all agents.

    Attributes:
        success: Whether the operation was successful
        data: The actual result data (structure varies by agent)
        error: Error message if operation failed
        metadata: Additional information (timestamps, tokens used, etc.)
    """
    success: bool = Field(..., description="Operation success status")
    data: Any = Field(default=None, description="Result data")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AgentConfig(BaseModel):
    """
    Configuration for agent behavior.

    Attributes:
        timeout: Maximum execution time in seconds
        retry_attempts: Number of retries on failure
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    timeout: int = Field(default=30, description="Timeout in seconds")
    retry_attempts: int = Field(default=3, description="Number of retry attempts")
    log_level: str = Field(default="INFO", description="Logging level")


class BaseAgent(ABC):
    """
    Abstract base class for all Study Buddy agents.

    All agents must inherit from this class and implement the execute() method.
    Provides common functionality for logging, error handling, and response formatting.

    Example:
        >>> class MyAgent(BaseAgent):
        ...     def execute(self, query: str) -> AgentResponse:
        ...         # Implementation here
        ...         return self._success_response(data=result)
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the base agent.

        Args:
            config: Optional configuration object. Uses defaults if not provided.
        """
        self.config = config or AgentConfig()
        self.logger = get_logger(self.__class__.__name__)
        self.logger.info(f"Initialized {self.__class__.__name__}")

    @abstractmethod
    def execute(self, *args, **kwargs) -> AgentResponse:
        """
        Execute the agent's primary function.

        This method must be implemented by all subclasses.

        Returns:
            AgentResponse: Standardized response object

        Raises:
            NotImplementedError: If subclass doesn't implement this method
        """
        raise NotImplementedError("Subclasses must implement execute() method")

    def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters.

        Override this method in subclasses for custom validation.

        Args:
            **kwargs: Parameters to validate

        Returns:
            bool: True if valid, False otherwise
        """
        return True

    def _success_response(
        self,
        data: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentResponse:
        """
        Create a successful response.

        Args:
            data: The result data to return
            metadata: Optional metadata dictionary

        Returns:
            AgentResponse: Success response with data
        """
        meta = metadata or {}
        meta["timestamp"] = datetime.utcnow().isoformat()
        meta["agent"] = self.__class__.__name__

        return AgentResponse(
            success=True,
            data=data,
            error=None,
            metadata=meta
        )

    def _error_response(
        self,
        error: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentResponse:
        """
        Create an error response.

        Args:
            error: Error message
            metadata: Optional metadata dictionary

        Returns:
            AgentResponse: Error response
        """
        self.logger.error(f"{self.__class__.__name__} error: {error}")

        meta = metadata or {}
        meta["timestamp"] = datetime.utcnow().isoformat()
        meta["agent"] = self.__class__.__name__

        return AgentResponse(
            success=False,
            data=None,
            error=error,
            metadata=meta
        )

    def log_execution(self, action: str, details: Optional[Dict[str, Any]] = None):
        """
        Log agent execution details.

        Args:
            action: Description of the action being performed
            details: Optional additional details to log
        """
        log_msg = f"{self.__class__.__name__} - {action}"
        if details:
            log_msg += f" - Details: {details}"
        self.logger.info(log_msg)

    def handle_exception(self, exception: Exception) -> AgentResponse:
        """
        Handle exceptions gracefully.

        Args:
            exception: The exception that was raised

        Returns:
            AgentResponse: Error response with exception details
        """
        error_msg = f"{type(exception).__name__}: {str(exception)}"
        return self._error_response(
            error=error_msg,
            metadata={"exception_type": type(exception).__name__}
        )


if __name__ == "__main__":
    # Example usage and testing
    print("BaseAgent - Testing")
    print("=" * 50)

    # Create a simple test agent
    class TestAgent(BaseAgent):
        def execute(self, message: str) -> AgentResponse:
            self.log_execution("Testing", {"message": message})
            return self._success_response(
                data={"echo": message},
                metadata={"length": len(message)}
            )

    # Test the agent
    agent = TestAgent()
    result = agent.execute("Hello, Study Buddy!")

    print(f"\nSuccess: {result.success}")
    print(f"Data: {result.data}")
    print(f"Metadata: {result.metadata}")

    # Test error response
    error_result = agent._error_response("Test error message")
    print(f"\nError Response:")
    print(f"Success: {error_result.success}")
    print(f"Error: {error_result.error}")

    print("\n" + "=" * 50)
    print("BaseAgent tests completed successfully!")
