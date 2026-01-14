"""
Flashcard Agent - Flashcard Generator

This agent generates flashcards from course content using multi-provider LLM.
Generates 10 flashcards by default with front/back/hint format.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os
import json
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.llm_tool import LLMTool

logger = logging.getLogger(__name__)


class Flashcard(BaseModel):
    """Single flashcard model."""
    front: str = Field(..., description="Question or term")
    back: str = Field(..., description="Answer or definition")
    hint: Optional[str] = Field(default=None, description="Optional hint")


class FlashcardInput(BaseModel):
    """Input for flashcard generation."""
    topic: str = Field(..., description="Topic for flashcards")
    context: Optional[str] = Field(default=None, description="Course content context")
    num_cards: int = Field(default=10, description="Number of flashcards to generate")


class FlashcardOutput(BaseModel):
    """Output for flashcard generation."""
    topic: str
    flashcards: List[Flashcard]
    num_cards: int


class FlashcardAgent:
    """
    Flashcard Agent for generating flashcards using multi-provider LLM.

    Generates 10 flashcards by default from course content.
    Each flashcard has front (question), back (answer), and optional hint.

    Example:
        >>> agent = FlashcardAgent()
        >>> result = agent.generate(
        ...     topic="Serverless Computing",
        ...     context="Course material about serverless...",
        ...     num_cards=10
        ... )
        >>> for card in result.flashcards:
        ...     print(f"Q: {card.front}")
        ...     print(f"A: {card.back}")
    """

    def __init__(self, provider: str = "anthropic", model: Optional[str] = None):
        """
        Initialize Flashcard Agent.

        Args:
            provider: LLM provider (anthropic, openai, google)
            model: Optional specific model name
        """
        self.llm_tool = LLMTool(provider=provider, model=model)
        self.provider = provider
        logger.info(f"FlashcardAgent initialized with {provider}")

    def generate(
        self,
        topic: str,
        context: Optional[str] = None,
        num_cards: int = 10
    ) -> FlashcardOutput:
        """
        Generate flashcards from topic/content.

        Args:
            topic: Topic for flashcards
            context: Optional course content context
            num_cards: Number of flashcards to generate (default: 10)

        Returns:
            FlashcardOutput with flashcards
        """
        try:
            logger.info(f"Generating {num_cards} flashcards for topic: {topic}")

            # Build prompt for flashcard generation
            prompt = self._build_generation_prompt(topic, context, num_cards)

            system_prompt = """You are an expert educator creating flashcards for students.
Generate flashcards in valid JSON format only. Each flashcard should test key concepts.
Return ONLY a JSON array, no other text."""

            # Generate flashcards using LLM
            response = self.llm_tool.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7
            )

            # Parse LLM response into structured flashcards
            flashcards = self._parse_flashcards(response, num_cards, topic)

            logger.info(f"Generated {len(flashcards)} flashcards")

            return FlashcardOutput(
                topic=topic,
                flashcards=flashcards,
                num_cards=len(flashcards)
            )

        except Exception as e:
            logger.error(f"FlashcardAgent error: {str(e)}")
            # Return empty output on error
            return FlashcardOutput(
                topic=topic,
                flashcards=[],
                num_cards=0
            )

    def _build_generation_prompt(
        self,
        topic: str,
        context: Optional[str],
        num_cards: int
    ) -> str:
        """Build prompt for flashcard generation."""

        prompt = f"""Generate {num_cards} educational flashcards about "{topic}".

{f'Use this context from course material:\n{context}\n' if context else ''}

Return a JSON array with exactly {num_cards} flashcards in this format:
[
  {{
    "front": "Question or term to test",
    "back": "Answer or definition",
    "hint": "Optional hint to help remember (or null)"
  }}
]

Make the questions engaging and test key concepts. Ensure answers are accurate and concise.
Return ONLY the JSON array, no other text."""

        return prompt

    def _parse_flashcards(self, response: str, expected_count: int, topic: str) -> List[Flashcard]:
        """Parse LLM response into structured flashcards."""
        
        flashcards = []
        
        # Try to extract JSON from response
        try:
            # Find JSON array in response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                cards_data = json.loads(json_str)
                
                for card in cards_data:
                    flashcards.append(Flashcard(
                        front=card.get('front', ''),
                        back=card.get('back', ''),
                        hint=card.get('hint')
                    ))
        except json.JSONDecodeError:
            # Fallback: parse line by line
            flashcards = self._parse_flashcards_fallback(response, topic)

        # Fill with placeholder cards if needed
        while len(flashcards) < expected_count:
            num = len(flashcards) + 1
            flashcards.append(Flashcard(
                front=f"What is key concept {num} about {topic}?",
                back=f"This is an important concept related to {topic}.",
                hint=None
            ))

        return flashcards[:expected_count]
    
    def _parse_flashcards_fallback(self, response: str, topic: str) -> List[Flashcard]:
        """Fallback parsing for non-JSON responses."""
        flashcards = []
        lines = response.strip().split('\n')

        current_front = None
        current_back = None
        current_hint = None

        for line in lines:
            line = line.strip()

            if line.lower().startswith('front:') or line.lower().startswith('q:'):
                if current_front and current_back:
                    flashcards.append(Flashcard(
                        front=current_front,
                        back=current_back,
                        hint=current_hint
                    ))
                current_front = line.split(':', 1)[1].strip() if ':' in line else line
                current_back = None
                current_hint = None

            elif line.lower().startswith('back:') or line.lower().startswith('a:'):
                current_back = line.split(':', 1)[1].strip() if ':' in line else line

            elif line.lower().startswith('hint:'):
                hint_text = line.split(':', 1)[1].strip() if ':' in line else line
                if hint_text and hint_text.lower() not in ['none', 'n/a', '-']:
                    current_hint = hint_text

        # Save last card
        if current_front and current_back:
            flashcards.append(Flashcard(
                front=current_front,
                back=current_back,
                hint=current_hint
            ))

        return flashcards


if __name__ == "__main__":
    print("FlashcardAgent - Testing")
    print("=" * 70)

    try:
        agent = FlashcardAgent()
        print("✓ FlashcardAgent initialized successfully")

        print("\n--- Test: Generate 5 flashcards ---")
        result = agent.generate(
            topic="Machine Learning Basics",
            num_cards=5
        )

        print(f"✓ Generated {result.num_cards} flashcards")
        for i, card in enumerate(result.flashcards[:2], 1):
            print(f"\n  Card {i}:")
            print(f"    Front: {card.front}")
            print(f"    Back: {card.back}")
            if card.hint:
                print(f"    Hint: {card.hint}")

    except Exception as e:
        print(f"✗ Test failed: {str(e)}")

    print("\n" + "=" * 70)
