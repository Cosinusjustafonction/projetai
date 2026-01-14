"""
Dashboard Workflow - User Statistics and Progress

LangGraph workflow that orchestrates:
1. DashboardAgent - Fetch user stats from MongoDB
2. GraphAgent - Get mastery levels from Neo4j (optional)

Returns: Complete dashboard data including XP, level, streak, activities
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.dashboard_agent import DashboardAgent
from agents.graph_agent import GraphAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class DashboardWorkflow(BaseWorkflow):
    """
    Dashboard Workflow - Aggregate user statistics.

    Flow:
        START → Dashboard → Graph (Mastery) → END

    Example:
        >>> workflow = DashboardWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "time_range": 7
        ... })
    """

    def __init__(self):
        """Initialize Dashboard workflow."""
        super().__init__(name="dashboard")
        self.dashboard_agent = DashboardAgent()
        self.graph_agent = GraphAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("dashboard", self._dashboard_node)
        workflow.add_node("mastery", self._mastery_node)

        # Define edges
        workflow.set_entry_point("dashboard")
        workflow.add_edge("dashboard", "mastery")
        workflow.add_edge("mastery", END)

        return workflow.compile()

    def _dashboard_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Dashboard node - Fetch user statistics."""
        try:
            user_id = state["user_id"]
            input_data = state["input_data"]
            time_range = input_data.get("time_range", 7)

            self.logger.info(f"Dashboard: Fetching stats for {user_id}")

            result = self.dashboard_agent.execute(
                user_id=user_id,
                time_range=time_range
            )

            if result.success:
                state["dashboard_output"] = result.data
                self.logger.info(f"Dashboard: Stats retrieved (Level {result.data.current_level}, {result.data.total_xp} XP)")
            else:
                state["error"] = f"Dashboard fetch failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _mastery_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Mastery node - Get concept mastery from Neo4j."""
        try:
            user_id = state["user_id"]
            dashboard_output = state.get("dashboard_output")

            # Get user's concept mastery
            mastery_result = self.graph_agent.get_user_mastery(user_id=user_id)

            mastery_data = []
            if mastery_result.success:
                mastery_data = mastery_result.data.get("concepts", [])
                self.logger.info(f"Mastery: Found {len(mastery_data)} concepts")

            # Create final output
            if dashboard_output:
                state["final_output"] = {
                    "user_id": user_id,
                    "total_xp": dashboard_output.total_xp,
                    "current_level": dashboard_output.current_level,
                    "streak_days": dashboard_output.streak_days,
                    "activities_completed": dashboard_output.activities_completed,
                    "courses_in_progress": dashboard_output.courses_in_progress,
                    "recent_activities": dashboard_output.recent_activities,
                    "xp_trend": dashboard_output.xp_trend,
                    "mastery": mastery_data
                }
            else:
                state["error"] = "No dashboard data available"

            return state
        except Exception as e:
            # Non-critical - continue without mastery
            dashboard_output = state.get("dashboard_output")
            if dashboard_output:
                state["final_output"] = {
                    "user_id": state["user_id"],
                    "total_xp": dashboard_output.total_xp,
                    "current_level": dashboard_output.current_level,
                    "streak_days": dashboard_output.streak_days,
                    "activities_completed": dashboard_output.activities_completed,
                    "courses_in_progress": dashboard_output.courses_in_progress,
                    "recent_activities": dashboard_output.recent_activities,
                    "xp_trend": dashboard_output.xp_trend,
                    "mastery": []
                }
            self.logger.warning(f"Mastery fetch failed: {str(e)}")
            return state


if __name__ == "__main__":
    print("DashboardWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = DashboardWorkflow()
        result = workflow.execute({
            "user_id": "alice_student",
            "time_range": 7
        })

        if result.success:
            print(f"✓ Dashboard data retrieved")
            print(f"  - User: {result.data['user_id']}")
            print(f"  - Level: {result.data['current_level']}")
            print(f"  - XP: {result.data['total_xp']}")
            print(f"  - Streak: {result.data['streak_days']} days")
            print(f"  - Activities: {result.data['activities_completed']}")
            print(f"  - Mastery concepts: {len(result.data.get('mastery', []))}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
