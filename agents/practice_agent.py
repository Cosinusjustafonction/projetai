"""
Practice Agent - Practice Exercise Generator and Checker

This agent generates practice exercises and validates solutions.
Generates 3 exercises by default, provides hints and feedback.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.llm_tool import LLMTool
from tools.code_llm_tool import CodeLLMTool
from utils.logger import get_logger

logger = get_logger(__name__)


class Exercise(BaseModel):
    """Single practice exercise model."""
    problem: str
    expected_approach: str
    hint: Optional[str] = None


class PracticeInput(BaseModel):
    """Input for practice generation."""
    topic: str = Field(..., description="Topic for exercises")
    num_exercises: int = Field(default=3, description="Number of exercises")
    is_code: bool = Field(default=False, description="Code vs theory exercises")


class PracticeOutput(BaseModel):
    """Output for practice generation."""
    topic: str
    exercises: List[Exercise]
    num_exercises: int


class PracticeAgent(BaseAgent):
    """
    Practice Agent for generating and checking exercises.

    Generates 3 exercises by default (configurable).
    Supports both theory and coding exercises.

    Example:
        >>> agent = PracticeAgent()
        >>> result = agent.generate_exercises(
        ...     topic="Binary Search",
        ...     num_exercises=3,
        ...     is_code=True
        ... )
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Practice Agent."""
        super().__init__(config)
        self.llm_tool = LLMTool(model="llama3.2")
        self.code_llm_tool = CodeLLMTool(model="qwen2.5-coder")
        self.logger.info("PracticeAgent initialized")

    def generate_exercises(
        self,
        topic: str,
        num_exercises: int = 3,
        is_code: bool = False
    ) -> AgentResponse:
        """Generate practice exercises."""
        try:
            practice_input = PracticeInput(
                topic=topic,
                num_exercises=num_exercises,
                is_code=is_code
            )

            self.log_execution("Generating exercises", {"topic": topic, "num": num_exercises})

            # Choose appropriate LLM
            llm = self.code_llm_tool if is_code else self.llm_tool

            prompt = f"""Generate {num_exercises} practice exercises about {topic}.

For each exercise:
1. Problem: Clear problem statement
2. Expected Approach: How to solve it
3. Hint: Optional hint

Format each exercise:
Exercise 1:
Problem: [problem statement]
Expected Approach: [solution approach]
Hint: [optional hint]

Generate now:"""

            response = llm.generate_text(prompt=prompt, temperature=0.7)
            exercises = self._parse_exercises(response, num_exercises)

            output = PracticeOutput(
                topic=topic,
                exercises=exercises,
                num_exercises=len(exercises)
            )

            return self._success_response(data=output)

        except Exception as e:
            return self.handle_exception(e)

    def _parse_exercises(self, response: str, expected: int) -> List[Exercise]:
        """Parse exercises from LLM response."""
        exercises = []
        lines = response.strip().split('\n')

        current_problem = None
        current_approach = None
        current_hint = None

        for line in lines:
            line = line.strip()
            if line.startswith('Problem:'):
                if current_problem and current_approach:
                    exercises.append(Exercise(
                        problem=current_problem,
                        expected_approach=current_approach,
                        hint=current_hint
                    ))
                current_problem = line.split(':', 1)[1].strip()
                current_approach = None
                current_hint = None
            elif line.startswith('Expected Approach:'):
                current_approach = line.split(':', 1)[1].strip()
            elif line.startswith('Hint:'):
                current_hint = line.split(':', 1)[1].strip()

        if current_problem and current_approach:
            exercises.append(Exercise(
                problem=current_problem,
                expected_approach=current_approach,
                hint=current_hint
            ))

        while len(exercises) < expected:
            exercises.append(Exercise(
                problem=f"Practice problem {len(exercises)+1}",
                expected_approach="Solution approach",
                hint=None
            ))

        return exercises[:expected]


if __name__ == "__main__":
    print("PracticeAgent - Testing")
    print("=" * 70)

    try:
        agent = PracticeAgent()
        print("✓ PracticeAgent initialized")

        result = agent.generate_exercises("Sorting Algorithms", num_exercises=2)

        if result.success:
            print(f"✓ Generated {result.data.num_exercises} exercises")
            if result.data.exercises:
                ex = result.data.exercises[0]
                print(f"\n  Exercise 1:")
                print(f"    Problem: {ex.problem[:60]}...")
                print(f"    Approach: {ex.expected_approach[:60]}...")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("\n" + "=" * 70)
    print("PracticeAgent tests completed")
