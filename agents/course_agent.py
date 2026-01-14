"""
Course Agent - LLM-based Explanation Generator

This agent generates educational explanations, summaries, and content
using multi-provider LLM (Anthropic, OpenAI, Google). It adapts explanations 
to different user levels (beginner, intermediate, advanced).
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
import sys
import os
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.llm_tool import LLMTool

logger = logging.getLogger(__name__)


# Prompt templates
DEEP_DIVE_PROMPT = """You are an expert educator. Provide a comprehensive, detailed explanation of the topic.

Topic: {topic}

{context_section}

Level: {level}

Provide:
1. Clear introduction to the concept
2. Detailed explanation with examples
3. Key technical details
4. Real-world applications
5. Summary of key points

Write in a clear, educational style appropriate for the {level} level.
Format your response in Markdown with headers and bullet points where appropriate."""

SUMMARY_PROMPT = """You are an expert educator. Provide a concise summary of the topic.

Topic: {topic}

{context_section}

Create a brief but comprehensive summary covering:
- Main concept definition
- Key points (3-5 bullet points)
- Why it matters

Keep the response concise but informative."""

NOTES_PROMPT = """You are an expert note-taker. Extract key notes from the following content.

Topic: {topic}

Content:
{context}

Create structured study notes with:
- Main concepts
- Key definitions
- Important points to remember
- Quick reference items

Format as clean, organized bullet points."""


class CourseInput(BaseModel):
    """Input model for Course Agent."""
    topic: str = Field(..., description="Topic to explain")
    context: Optional[str] = Field(default=None, description="Additional context from RAG")
    level: str = Field(default="intermediate", description="User level: beginner, intermediate, advanced")
    explanation_type: str = Field(default="deep_dive", description="Type: deep_dive, summary, notes")


class CourseOutput(BaseModel):
    """Output model for Course Agent."""
    topic: str = Field(..., description="Topic that was explained")
    explanation: str = Field(..., description="Generated explanation")
    level: str = Field(..., description="Level of explanation")
    key_points: List[str] = Field(default_factory=list, description="Key takeaways")


class CourseAgent:
    """
    Course Agent for generating educational content using LLM.

    Uses multi-provider LLM to create explanations adapted to the user's level.
    Can generate deep dives, summaries, or notes.

    Example:
        >>> agent = CourseAgent()
        >>> result = agent.generate(
        ...     topic="Serverless Computing",
        ...     context="Cloud computing context...",
        ...     level="beginner"
        ... )
        >>> print(result.explanation)
    """

    def __init__(self, provider: str = "anthropic", model: Optional[str] = None):
        """
        Initialize Course Agent.

        Args:
            provider: LLM provider (anthropic, openai, google)
            model: Optional specific model name
        """
        self.llm_tool = LLMTool(provider=provider, model=model)
        self.provider = provider
        logger.info(f"CourseAgent initialized with {provider}")

    def generate(
        self,
        topic: str,
        context: Optional[str] = None,
        level: str = "intermediate",
        explanation_type: str = "deep_dive"
    ) -> CourseOutput:
        """
        Generate educational explanation for a topic.

        Args:
            topic: The topic to explain
            context: Optional context from RAG/other sources
            level: User level (beginner/intermediate/advanced)
            explanation_type: Type of explanation (deep_dive/summary/notes)

        Returns:
            CourseOutput with explanation
        """
        try:
            logger.info(f"Generating {explanation_type} for topic: {topic}")

            # Prepare context section
            context_section = ""
            if context:
                context_section = f"Context from course material:\n{context}"

            # Select prompt template
            if explanation_type == "summary":
                prompt = SUMMARY_PROMPT.format(
                    topic=topic,
                    context_section=context_section
                )
            elif explanation_type == "notes":
                prompt = NOTES_PROMPT.format(
                    topic=topic,
                    context=context or "No additional context provided."
                )
            else:
                prompt = DEEP_DIVE_PROMPT.format(
                    topic=topic,
                    context_section=context_section,
                    level=level
                )

            # Generate response
            system_prompt = "You are an expert educator who creates clear, engaging educational content."
            explanation = self.llm_tool.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7
            )

            # Extract key points (simple extraction)
            key_points = self._extract_key_points(explanation)

            return CourseOutput(
                topic=topic,
                explanation=explanation,
                level=level,
                key_points=key_points
            )

        except Exception as e:
            logger.error(f"CourseAgent error: {str(e)}")
            return CourseOutput(
                topic=topic,
                explanation=f"Error generating explanation: {str(e)}",
                level=level,
                key_points=[]
            )

    def _extract_key_points(self, text: str) -> List[str]:
        """Extract key points from generated text."""
        key_points = []
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('- ') or line.startswith('* '):
                point = line[2:].strip()
                if len(point) > 10 and len(point) < 200:
                    key_points.append(point)
        return key_points[:5]  # Return top 5 points

    def deep_dive(self, topic: str, context: Optional[str] = None, level: str = "intermediate") -> CourseOutput:
        """Generate a detailed deep dive explanation."""
        return self.generate(topic, context, level, "deep_dive")

    def summary(self, topic: str, context: Optional[str] = None) -> CourseOutput:
        """Generate a concise summary."""
        return self.generate(topic, context, "intermediate", "summary")

    def notes(self, topic: str, context: str) -> CourseOutput:
        """Extract study notes from content."""
        return self.generate(topic, context, "intermediate", "notes")


if __name__ == "__main__":
    print("CourseAgent - Testing")
    print("=" * 70)

    try:
        agent = CourseAgent()
        print("✓ CourseAgent initialized successfully")

        # Test summary generation
        print("\n--- Test: Generate summary for 'Machine Learning' ---")
        result = agent.summary("Machine Learning")

        print(f"✓ Summary generated")
        print(f"  - Topic: {result.topic}")
        print(f"  - Length: {len(result.explanation)} chars")
        print(f"  - Preview: {result.explanation[:200]}...")

    except Exception as e:
        print(f"✗ Test failed: {str(e)}")

    print("\n" + "=" * 70)
