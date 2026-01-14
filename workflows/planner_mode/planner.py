"""
Planner Workflow - Generate Personalized Study Schedule

LangGraph workflow that orchestrates:
1. PlannerAgent - Generate study plan based on target concepts
2. GraphAgent - Get concept prerequisites from Neo4j
3. XPAgent - Award XP for planning

Returns: Weekly study schedule with sessions and timeslots
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.planner_agent import PlannerAgent
from agents.graph_agent import GraphAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class PlannerWorkflow(BaseWorkflow):
    """
    Planner Workflow - Generate personalized study schedules.

    Flow:
        START → Planner → XP → END

    Example:
        >>> workflow = PlannerWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "target_concepts": ["Neural Networks", "Deep Learning"],
        ...     "available_hours_per_day": 2
        ... })
    """

    def __init__(self):
        """Initialize Planner workflow."""
        super().__init__(name="planner")
        self.planner_agent = PlannerAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("planner")
        workflow.add_edge("planner", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _planner_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Planner node - Generate study schedule."""
        try:
            input_data = state["input_data"]
            user_id = state["user_id"]
            target_concepts = input_data.get("target_concepts", [])
            hours_per_day = input_data.get("available_hours_per_day", 2)

            self.logger.info(f"Planner: Generating plan for {len(target_concepts)} concepts")

            result = self.planner_agent.execute(
                user_id=user_id,
                target_concepts=target_concepts,
                available_hours_per_day=hours_per_day
            )

            if result.success:
                state["planner_output"] = result.data
                state["final_output"] = {
                    "user_id": user_id,
                    "target_concepts": target_concepts,
                    "plan_duration_days": result.data.plan_duration_days,
                    "total_concepts": result.data.total_concepts,
                    "study_sessions": [
                        {
                            "day": session.day,
                            "time_slot": session.time_slot,
                            "concept": session.concept,
                            "duration_hours": session.duration_hours,
                            "activities": session.activities
                        }
                        for session in result.data.study_sessions
                    ],
                    "xp_awarded": 30
                }
                self.logger.info(f"Planner: Generated {result.data.plan_duration_days}-day plan")
            else:
                state["error"] = f"Planning failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP for planning."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=30,  # Planning gives 30 XP
                activity_type="study_planning"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("PlannerWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = PlannerWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "target_concepts": ["Docker", "Kubernetes", "Cloud Computing"],
            "available_hours_per_day": 2
        })

        if result.success:
            print(f"✓ Study plan generated")
            print(f"  - Duration: {result.data['plan_duration_days']} days")
            print(f"  - Concepts: {result.data['total_concepts']}")
            print(f"  - Sessions: {len(result.data['study_sessions'])}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
