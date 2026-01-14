"""
Planner Agent - Study Schedule Generator

This agent generates personalized study plans by analyzing timetables
and using the knowledge graph to sequence concepts.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.graph_query_tool import GraphQueryTool
from utils.logger import get_logger

logger = get_logger(__name__)


class PlannerInput(BaseModel):
    """Input for planner."""
    user_id: str = Field(..., description="User ID")
    target_concepts: List[str] = Field(..., description="Concepts to learn")
    available_hours_per_day: int = Field(default=2, description="Study hours per day")


class StudySession(BaseModel):
    """Single study session."""
    day: str
    time_slot: str
    concept: str
    duration_hours: int
    activities: List[str]


class PlannerOutput(BaseModel):
    """Output for planner."""
    user_id: str
    plan_duration_days: int
    study_sessions: List[StudySession]
    total_concepts: int


class PlannerAgent(BaseAgent):
    """
    Planner Agent for generating study schedules.

    Uses Neo4j knowledge graph to sequence concepts by prerequisites.
    Generates weekly study plans with time slots.

    Example:
        >>> agent = PlannerAgent()
        >>> result = agent.execute(
        ...     user_id="alice",
        ...     target_concepts=["Neural Networks", "Deep Learning"],
        ...     available_hours_per_day=2
        ... )
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Planner Agent."""
        super().__init__(config)
        self.graph_tool = GraphQueryTool()
        self.logger.info("PlannerAgent initialized")

    def execute(
        self,
        user_id: str,
        target_concepts: List[str],
        available_hours_per_day: int = 2
    ) -> AgentResponse:
        """Generate study plan."""
        try:
            planner_input = PlannerInput(
                user_id=user_id,
                target_concepts=target_concepts,
                available_hours_per_day=available_hours_per_day
            )

            self.log_execution("Generating study plan", {"concepts": len(target_concepts)})

            # Get learning path with prerequisites
            all_concepts = []
            for concept in target_concepts:
                path = self.graph_tool.get_learning_path(
                    target_concept=concept,
                    known_concepts=[]
                )
                all_concepts.extend([step.get("concept") for step in path])

            # Remove duplicates while preserving order
            ordered_concepts = list(dict.fromkeys(all_concepts))

            # Generate study sessions
            sessions = self._generate_sessions(
                ordered_concepts,
                available_hours_per_day
            )

            output = PlannerOutput(
                user_id=user_id,
                plan_duration_days=len(sessions),
                study_sessions=sessions,
                total_concepts=len(ordered_concepts)
            )

            return self._success_response(data=output)

        except Exception as e:
            return self.handle_exception(e)

    def _generate_sessions(
        self,
        concepts: List[str],
        hours_per_day: int
    ) -> List[StudySession]:
        """Generate study sessions from concepts."""
        sessions = []
        current_day = datetime.now()

        for i, concept in enumerate(concepts):
            session = StudySession(
                day=current_day.strftime("%Y-%m-%d"),
                time_slot="Morning" if i % 2 == 0 else "Evening",
                concept=concept,
                duration_hours=hours_per_day,
                activities=["Deep Dive", "Flashcards", "Practice"]
            )
            sessions.append(session)

            # Next day if evening session
            if i % 2 == 1:
                current_day += timedelta(days=1)

        return sessions


if __name__ == "__main__":
    print("PlannerAgent - Testing")
    print("=" * 70)

    try:
        agent = PlannerAgent()
        print("✓ PlannerAgent initialized")

        result = agent.execute(
            user_id="test_user",
            target_concepts=["Serverless Functions", "Cloud Computing"],
            available_hours_per_day=2
        )

        if result.success:
            print(f"✓ Plan generated")
            print(f"  - Duration: {result.data.plan_duration_days} days")
            print(f"  - Concepts: {result.data.total_concepts}")
            print(f"  - Sessions: {len(result.data.study_sessions)}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("\n" + "=" * 70)
    print("PlannerAgent tests completed")
