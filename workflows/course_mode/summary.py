"""
Summary Workflow - Quick Concept Summary

LangGraph workflow that orchestrates:
1. RAGAgent - Retrieve relevant content chunks
2. CourseAgent - Generate concise summary
3. XPAgent - Award XP for completion

Returns: Brief summary with key points (faster than deep dive)
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.rag_agent import RAGAgent
from agents.course_agent import CourseAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class SummaryWorkflow(BaseWorkflow):
    """
    Summary Workflow - Generate quick concept summaries.

    Flow:
        START → RAG → Course → XP → END

    Example:
        >>> workflow = SummaryWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "topic": "Binary Search",
        ...     "course": "Algorithms"
        ... })
    """

    def __init__(self):
        """Initialize Summary workflow."""
        super().__init__(name="summary")
        self.rag_agent = RAGAgent()
        self.course_agent = CourseAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("course", self._course_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("rag")
        workflow.add_edge("rag", "course")
        workflow.add_edge("course", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _rag_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """RAG node - Retrieve relevant content."""
        try:
            input_data = state["input_data"]
            result = self.rag_agent.execute(
                query=input_data.get("topic"),
                course=input_data.get("course"),
                module=input_data.get("module"),
                top_k=3  # Less context for summaries
            )

            if result.success:
                state["rag_output"] = result.data
            else:
                state["error"] = f"RAG failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _course_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Course node - Generate summary."""
        try:
            input_data = state["input_data"]
            rag_output = state.get("rag_output")
            context = rag_output.combined_context if rag_output else None

            result = self.course_agent.generate_summary(
                topic=input_data.get("topic"),
                context=context
            )

            if result.success:
                state["course_output"] = result.data
                state["final_output"] = {
                    "topic": input_data.get("topic"),
                    "summary": result.data.summary,
                    "key_points": result.data.key_points,
                    "xp_awarded": 30
                }
            else:
                state["error"] = f"Course failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award experience points."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=30,  # Summary gives 30 XP
                activity_type="summary"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("SummaryWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = SummaryWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "topic": "Docker Containers"
        })

        if result.success:
            print(f"✓ Summary generated")
            print(f"  - Topic: {result.data['topic']}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
