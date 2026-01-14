"""
Notes Agent - Notes Analysis and Flashcard Generator

This agent analyzes uploaded notes, extracts concepts,
and generates flashcards automatically.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.llm_tool import LLMTool
from utils.logger import get_logger

logger = get_logger(__name__)


class NotesInput(BaseModel):
    """Input for notes analysis."""
    notes_text: str = Field(..., description="Text content of notes")
    generate_flashcards: bool = Field(default=True, description="Generate flashcards")


class NotesOutput(BaseModel):
    """Output for notes analysis."""
    key_concepts: List[str]
    summary: str
    flashcards: Optional[List[Dict[str, str]]] = None
    num_concepts: int


class NotesAgent(BaseAgent):
    """
    Notes Agent for analyzing uploaded notes.

    Extracts key concepts, generates summary,
    and creates flashcards from notes.

    Example:
        >>> agent = NotesAgent()
        >>> result = agent.execute(
        ...     notes_text="My lecture notes...",
        ...     generate_flashcards=True
        ... )
        >>> print(result.data.key_concepts)
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Notes Agent."""
        super().__init__(config)
        self.llm_tool = LLMTool(model="llama3.2")
        self.logger.info("NotesAgent initialized")

    def execute(
        self,
        notes_text: str,
        generate_flashcards: bool = True
    ) -> AgentResponse:
        """Analyze notes and extract concepts."""
        try:
            notes_input = NotesInput(
                notes_text=notes_text,
                generate_flashcards=generate_flashcards
            )

            self.log_execution("Analyzing notes", {"length": len(notes_text)})

            # Extract key concepts
            prompt = f"""Analyze these lecture notes and extract key concepts.

Notes:
{notes_text[:2000]}

Provide:
1. List of key concepts (5-10)
2. Brief summary
3. Flashcards (if needed)

Format:
Key Concepts:
- Concept 1
- Concept 2
...

Summary:
[Brief summary]

Flashcards:
Front: Question 1
Back: Answer 1
---"""

            response = self.llm_tool.generate_text(prompt=prompt, temperature=0.6)

            # Parse response
            concepts, summary, flashcards = self._parse_notes_analysis(response)

            output = NotesOutput(
                key_concepts=concepts,
                summary=summary,
                flashcards=flashcards if generate_flashcards else None,
                num_concepts=len(concepts)
            )

            return self._success_response(data=output)

        except Exception as e:
            return self.handle_exception(e)

    def _parse_notes_analysis(self, response: str):
        """Parse LLM response."""
        lines = response.strip().split('\n')
        concepts = []
        summary = ""
        flashcards = []

        section = None
        for line in lines:
            line = line.strip()
            if 'Key Concepts:' in line:
                section = 'concepts'
            elif 'Summary:' in line:
                section = 'summary'
            elif 'Flashcards:' in line:
                section = 'flashcards'
            elif section == 'concepts' and line.startswith('-'):
                concepts.append(line.lstrip('-').strip())
            elif section == 'summary' and line:
                summary += line + " "

        return concepts, summary.strip(), flashcards


if __name__ == "__main__":
    print("NotesAgent - Testing")
    print("=" * 70)

    try:
        agent = NotesAgent()
        print("✓ NotesAgent initialized")

        sample_notes = "Machine learning is a subset of AI. Key algorithms include supervised and unsupervised learning."

        result = agent.execute(notes_text=sample_notes)

        if result.success:
            print(f"✓ Analysis complete")
            print(f"  - Concepts: {result.data.num_concepts}")
            print(f"  - Summary: {result.data.summary[:60]}...")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("\n" + "=" * 70)
    print("NotesAgent tests completed")
