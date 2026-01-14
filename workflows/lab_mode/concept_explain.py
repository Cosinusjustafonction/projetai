"""
Concept Explain Workflow - Explain Lab Theory

LangGraph workflow that orchestrates:
1. RAGAgent - Retrieve relevant theory content
2. GraphAgent - Get lab context from Neo4j
3. CourseAgent - Generate theoretical explanation
4. XPAgent - Award XP

Returns: Theoretical explanation of concepts behind the lab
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
from utils.logger import get_logger

logger = get_logger(__name__)


class ConceptExplainWorkflow(BaseWorkflow):
    """
    Concept Explain Workflow - Explain theory behind lab exercises.

    Flow:
        START → RAG → Graph → Course → XP → END

    Example:
        >>> workflow = ConceptExplainWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "lab_name": "Docker Containers Lab",
        ...     "concept": "containerization"
        ... })
    """

    def __init__(self):
        """Initialize Concept Explain workflow."""
        super().__init__(name="concept_explain")
        self.rag_agent = RAGAgent()
        self.graph_agent = GraphAgent()
        self.course_agent = CourseAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("graph", self._graph_node)
        workflow.add_node("course", self._course_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("rag")
        workflow.add_edge("rag", "graph")
        workflow.add_edge("graph", "course")
        workflow.add_edge("course", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _rag_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """RAG node - Retrieve theoretical content."""
        try:
            input_data = state["input_data"]
            concept = input_data.get("concept", input_data.get("lab_name"))

            result = self.rag_agent.execute(
                query=concept,
                course=input_data.get("course"),
                top_k=5
            )

            if result.success:
                state["rag_output"] = result.data
            else:
                state["error"] = f"RAG failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _graph_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Graph node - Get lab context."""
        try:
            input_data = state["input_data"]
            lab_name = input_data.get("lab_name")

            # Get lab details for context
            result = self.graph_agent.get_lab_details(lab_name=lab_name)

            if result.success:
                state["graph_output"] = result.data
            else:
                # Non-critical - continue without lab context
                state["graph_output"] = {}
                self.logger.warning(f"Lab details not found: {result.error}")

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _course_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Course node - Generate theoretical explanation."""
        try:
            input_data = state["input_data"]
            rag_output = state.get("rag_output")
            graph_output = state.get("graph_output", {})

            concept = input_data.get("concept", input_data.get("lab_name"))
            context = rag_output.combined_context if rag_output else None

            result = self.course_agent.explain_concept(
                concept=concept,
                context=context,
                prerequisites=graph_output.get("prerequisites", [])
            )

            if result.success:
                state["course_output"] = result.data
                state["final_output"] = {
                    "lab_name": input_data.get("lab_name"),
                    "concept": concept,
                    "explanation": result.data.explanation,
                    "key_points": result.data.key_points,
                    "xp_awarded": 25
                }
            else:
                state["error"] = f"Explanation generation failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=25,  # Concept explanation gives 25 XP
                activity_type="concept_explain"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("ConceptExplainWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = ConceptExplainWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "lab_name": "Docker Networking Lab",
            "concept": "Container Networking"
        })

        if result.success:
            print(f"✓ Concept explained")
            print(f"  - Lab: {result.data['lab_name']}")
            print(f"  - Concept: {result.data['concept']}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
