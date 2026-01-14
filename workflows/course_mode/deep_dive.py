"""
Deep Dive Workflow - Detailed Concept Explanation

LangGraph workflow that orchestrates:
1. RAGAgent - Retrieve relevant content chunks
2. GraphAgent - Get prerequisite concepts
3. CourseAgent - Generate detailed explanation
4. XPAgent - Award XP for completion
5. DashboardAgent - Update user stats

Returns: Comprehensive explanation with context and prerequisites
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.rag_agent import RAGAgent
from agents.graph_agent import GraphAgent
from agents.course_agent import CourseAgent
from agents.xp_agent import XPAgent
from agents.dashboard_agent import DashboardAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class DeepDiveWorkflow(BaseWorkflow):
    """
    Deep Dive Workflow - Generate detailed concept explanations.

    Flow:
        START → RAG → Graph → Course → XP → Dashboard → END

    Example:
        >>> workflow = DeepDiveWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "topic": "Neural Networks",
        ...     "course": "Machine Learning",
        ...     "module": "Deep Learning"
        ... })
        >>> print(result.data["explanation"])
    """

    def __init__(self):
        """Initialize Deep Dive workflow."""
        super().__init__(name="deep_dive")
        self.rag_agent = RAGAgent()
        self.graph_agent = GraphAgent()
        self.course_agent = CourseAgent()
        self.xp_agent = XPAgent()
        self.dashboard_agent = DashboardAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        # Create graph
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("graph", self._graph_node)
        workflow.add_node("course", self._course_node)
        workflow.add_node("xp", self._xp_node)
        workflow.add_node("dashboard", self._dashboard_node)

        # Define edges
        workflow.set_entry_point("rag")
        workflow.add_edge("rag", "graph")
        workflow.add_edge("graph", "course")
        workflow.add_edge("course", "xp")
        workflow.add_edge("xp", "dashboard")
        workflow.add_edge("dashboard", END)

        return workflow.compile()

    def _rag_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """RAG node - Retrieve relevant content."""
        try:
            input_data = state["input_data"]
            topic = input_data.get("topic")
            course = input_data.get("course")
            module = input_data.get("module")

            self.logger.info(f"RAG: Searching for '{topic}'")

            result = self.rag_agent.execute(
                query=topic,
                course=course,
                module=module,
                top_k=5
            )

            if result.success:
                state["rag_output"] = result.data
                self.logger.info(f"RAG: Found {result.data.num_chunks} chunks")
            else:
                state["error"] = f"RAG failed: {result.error}"

            return state

        except Exception as e:
            return self._handle_error(state, f"RAG node error: {str(e)}")

    def _graph_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Graph node - Get prerequisites."""
        try:
            input_data = state["input_data"]
            topic = input_data.get("topic")

            self.logger.info(f"Graph: Getting prerequisites for '{topic}'")

            result = self.graph_agent.get_prerequisites(concept_name=topic)

            if result.success:
                state["graph_output"] = result.data
                self.logger.info(f"Graph: Found {len(result.data.prerequisites)} prerequisites")
            else:
                # Non-critical - continue without prerequisites
                state["graph_output"] = {"prerequisites": [], "relationships": []}
                self.logger.warning(f"Graph: {result.error}")

            return state

        except Exception as e:
            return self._handle_error(state, f"Graph node error: {str(e)}")

    def _course_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Course node - Generate explanation."""
        try:
            input_data = state["input_data"]
            topic = input_data.get("topic")
            rag_output = state.get("rag_output")
            graph_output = state.get("graph_output", {})

            # Get context from RAG
            context = rag_output.combined_context if rag_output else None

            # Get prerequisites from Graph
            prerequisites = graph_output.get("prerequisites", [])

            self.logger.info(f"Course: Generating explanation for '{topic}'")

            result = self.course_agent.explain_concept(
                concept=topic,
                context=context,
                prerequisites=prerequisites
            )

            if result.success:
                state["course_output"] = result.data
                self.logger.info(f"Course: Generated explanation ({len(result.data.explanation)} chars)")
            else:
                state["error"] = f"Course failed: {result.error}"

            return state

        except Exception as e:
            return self._handle_error(state, f"Course node error: {str(e)}")

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award experience points."""
        try:
            user_id = state["user_id"]

            self.logger.info(f"XP: Awarding points for deep dive")

            result = self.xp_agent.execute(
                user_id=user_id,
                amount=50,  # Deep dive gives 50 XP
                activity_type="deep_dive"
            )

            if result.success:
                state["xp_output"] = result.data
                self.logger.info(f"XP: Awarded 50 XP (total: {result.data.total_xp})")
            else:
                # Non-critical - continue without XP
                self.logger.warning(f"XP: {result.error}")

            return state

        except Exception as e:
            return self._handle_error(state, f"XP node error: {str(e)}")

    def _dashboard_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Dashboard node - Update stats and create final output."""
        try:
            user_id = state["user_id"]
            course_output = state.get("course_output")
            graph_output = state.get("graph_output", {})
            xp_output = state.get("xp_output")

            self.logger.info(f"Dashboard: Updating stats for {user_id}")

            # Get dashboard stats
            dashboard_result = self.dashboard_agent.execute(user_id=user_id)

            if dashboard_result.success:
                state["dashboard_output"] = dashboard_result.data

            # Create final output
            state["final_output"] = {
                "topic": state["input_data"].get("topic"),
                "explanation": course_output.explanation if course_output else None,
                "key_points": course_output.key_points if course_output else [],
                "prerequisites": graph_output.get("prerequisites", []),
                "xp_awarded": 50,
                "total_xp": xp_output.total_xp if xp_output else 0,
                "level": xp_output.current_level if xp_output else 1,
                "leveled_up": xp_output.leveled_up if xp_output else False
            }

            self.logger.info(f"Deep Dive: Completed successfully")
            return state

        except Exception as e:
            return self._handle_error(state, f"Dashboard node error: {str(e)}")


if __name__ == "__main__":
    print("DeepDiveWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = DeepDiveWorkflow()
        print("✓ DeepDiveWorkflow initialized")

        result = workflow.execute({
            "user_id": "test_user",
            "topic": "Serverless Functions",
            "course": "Cloud Computing",
            "module": "Azure"
        })

        if result.success:
            print(f"✓ Workflow completed")
            print(f"  - Topic: {result.data['topic']}")
            print(f"  - Explanation: {result.data['explanation'][:80] if result.data['explanation'] else 'N/A'}...")
            print(f"  - Prerequisites: {len(result.data['prerequisites'])}")
            print(f"  - XP Awarded: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("\n" + "=" * 70)
    print("DeepDiveWorkflow test completed")
