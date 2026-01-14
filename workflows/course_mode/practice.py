"""
Practice Workflow - Generate and Check Practice Exercises

LangGraph workflow that orchestrates:
1. RAGAgent - Retrieve relevant content
2. PracticeAgent - Generate 3 exercises
3. [User solves externally]
4. PracticeAgent - Check solution (optional)
5. XPAgent - Award XP

Returns: Practice exercises with hints and expected approaches
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.rag_agent import RAGAgent
from agents.practice_agent import PracticeAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class PracticeWorkflow(BaseWorkflow):
    """
    Practice Workflow - Generate practice exercises.

    Flow:
        START → RAG → Practice → XP → END

    Example:
        >>> workflow = PracticeWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "topic": "Recursion",
        ...     "num_exercises": 3,
        ...     "is_code": True
        ... })
    """

    def __init__(self):
        """Initialize Practice workflow."""
        super().__init__(name="practice")
        self.rag_agent = RAGAgent()
        self.practice_agent = PracticeAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("practice", self._practice_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("rag")
        workflow.add_edge("rag", "practice")
        workflow.add_edge("practice", "xp")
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
                top_k=4
            )

            if result.success:
                state["rag_output"] = result.data
            else:
                state["error"] = f"RAG failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _practice_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Practice node - Generate exercises."""
        try:
            input_data = state["input_data"]
            rag_output = state.get("rag_output")
            context = rag_output.combined_context if rag_output else None

            result = self.practice_agent.generate_exercises(
                topic=input_data.get("topic"),
                num_exercises=input_data.get("num_exercises", 3),
                is_code=input_data.get("is_code", False)
            )

            if result.success:
                state["practice_output"] = result.data
                state["final_output"] = {
                    "topic": input_data.get("topic"),
                    "exercises": [
                        {
                            "problem": ex.problem,
                            "expected_approach": ex.expected_approach,
                            "hint": ex.hint
                        }
                        for ex in result.data.exercises
                    ],
                    "num_exercises": result.data.num_exercises,
                    "is_code": input_data.get("is_code", False),
                    "xp_awarded": 35
                }
            else:
                state["error"] = f"Practice generation failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award experience points."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=35,  # Practice gives 35 XP
                activity_type="practice"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("PracticeWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = PracticeWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "topic": "Binary Trees",
            "num_exercises": 3,
            "is_code": True
        })

        if result.success:
            print(f"✓ Exercises generated")
            print(f"  - Topic: {result.data['topic']}")
            print(f"  - Exercises: {result.data['num_exercises']}")
            print(f"  - Type: {'Code' if result.data['is_code'] else 'Theory'}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
