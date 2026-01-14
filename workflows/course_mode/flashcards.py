"""
Flashcards Workflow - Generate and Store Flashcards

LangGraph workflow that orchestrates:
1. RAGAgent - Retrieve relevant content
2. FlashcardAgent - Generate flashcards
3. XPAgent - Award XP for completion

Returns: 10 flashcards for spaced repetition
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.rag_agent import RAGAgent
from agents.flashcard_agent import FlashcardAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class FlashcardsWorkflow(BaseWorkflow):
    """
    Flashcards Workflow - Generate flashcards for spaced repetition.

    Flow:
        START → RAG → Flashcard → XP → END

    Example:
        >>> workflow = FlashcardsWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "topic": "Python Decorators",
        ...     "num_cards": 10
        ... })
    """

    def __init__(self):
        """Initialize Flashcards workflow."""
        super().__init__(name="flashcards")
        self.rag_agent = RAGAgent()
        self.flashcard_agent = FlashcardAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("flashcard", self._flashcard_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("rag")
        workflow.add_edge("rag", "flashcard")
        workflow.add_edge("flashcard", "xp")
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
                top_k=5
            )

            if result.success:
                state["rag_output"] = result.data
            else:
                state["error"] = f"RAG failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _flashcard_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Flashcard node - Generate flashcards."""
        try:
            input_data = state["input_data"]
            rag_output = state.get("rag_output")
            context = rag_output.combined_context if rag_output else None

            result = self.flashcard_agent.execute(
                topic=input_data.get("topic"),
                context=context,
                num_cards=input_data.get("num_cards", 10)
            )

            if result.success:
                state["flashcard_output"] = result.data
                state["final_output"] = {
                    "topic": input_data.get("topic"),
                    "flashcards": [
                        {
                            "front": card.front,
                            "back": card.back,
                            "hint": card.hint
                        }
                        for card in result.data.flashcards
                    ],
                    "num_cards": result.data.num_cards,
                    "xp_awarded": 40
                }
            else:
                state["error"] = f"Flashcard generation failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award experience points."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=40,  # Flashcards give 40 XP
                activity_type="flashcards"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("FlashcardsWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = FlashcardsWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "topic": "Kubernetes Pods",
            "num_cards": 10
        })

        if result.success:
            print(f"✓ Flashcards generated")
            print(f"  - Topic: {result.data['topic']}")
            print(f"  - Cards: {result.data['num_cards']}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
