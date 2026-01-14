"""
Notes Analysis Workflow - Parse and Process Uploaded Notes

LangGraph workflow that orchestrates:
1. NotesAgent - Extract concepts and summary
2. FlashcardAgent - Generate flashcards from concepts
3. GraphAgent - Update mastery in Neo4j
4. XPAgent - Award XP for uploading notes

Returns: Key concepts, summary, and flashcards
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.notes_agent import NotesAgent
from agents.flashcard_agent import FlashcardAgent
from agents.graph_agent import GraphAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class NotesWorkflow(BaseWorkflow):
    """
    Notes Workflow - Analyze uploaded notes.

    Flow:
        START → Notes → Flashcards → Graph → XP → END

    Example:
        >>> workflow = NotesWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "notes_text": "My lecture notes on machine learning...",
        ...     "generate_flashcards": True
        ... })
    """

    def __init__(self):
        """Initialize Notes workflow."""
        super().__init__(name="notes")
        self.notes_agent = NotesAgent()
        self.flashcard_agent = FlashcardAgent()
        self.graph_agent = GraphAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("notes", self._notes_node)
        workflow.add_node("flashcards", self._flashcards_node)
        workflow.add_node("graph", self._graph_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("notes")
        workflow.add_edge("notes", "flashcards")
        workflow.add_edge("flashcards", "graph")
        workflow.add_edge("graph", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _notes_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Notes node - Extract concepts and summary."""
        try:
            input_data = state["input_data"]

            result = self.notes_agent.execute(
                notes_text=input_data.get("notes_text"),
                generate_flashcards=False  # We generate separately for better control
            )

            if result.success:
                state["notes_output"] = result.data
                self.logger.info(f"Notes: Extracted {result.data.num_concepts} concepts")
            else:
                state["error"] = f"Notes analysis failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _flashcards_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Flashcards node - Generate flashcards from concepts."""
        try:
            input_data = state["input_data"]
            notes_output = state.get("notes_output")

            # Only generate if requested
            if not input_data.get("generate_flashcards", True):
                state["flashcard_output"] = None
                return state

            # Use extracted concepts as context
            concepts_text = "\\n".join(notes_output.key_concepts) if notes_output else ""

            result = self.flashcard_agent.execute(
                topic=input_data.get("topic", "Notes Summary"),
                context=concepts_text,
                num_cards=min(notes_output.num_concepts, 10) if notes_output else 5
            )

            if result.success:
                state["flashcard_output"] = result.data
                self.logger.info(f"Flashcards: Generated {result.data.num_cards} cards")
            else:
                # Non-critical - continue without flashcards
                state["flashcard_output"] = None
                self.logger.warning(f"Flashcards: {result.error}")

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _graph_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Graph node - Update concept mastery in Neo4j."""
        try:
            notes_output = state.get("notes_output")
            user_id = state["user_id"]

            if not notes_output or not notes_output.key_concepts:
                return state

            # Update mastery for each concept
            for concept in notes_output.key_concepts:
                self.graph_agent.update_mastery(
                    user_id=user_id,
                    concept_name=concept,
                    mastery_level=1  # Initial exposure
                )

            state["graph_output"] = {
                "concepts_updated": len(notes_output.key_concepts)
            }
            self.logger.info(f"Graph: Updated mastery for {len(notes_output.key_concepts)} concepts")

            return state
        except Exception as e:
            # Non-critical error
            self.logger.warning(f"Graph update failed: {str(e)}")
            return state

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP for notes upload."""
        try:
            notes_output = state.get("notes_output")
            flashcard_output = state.get("flashcard_output")

            # Award XP based on number of concepts
            xp_amount = 25 + (notes_output.num_concepts * 5 if notes_output else 0)
            xp_amount = min(xp_amount, 100)  # Cap at 100 XP

            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=xp_amount,
                activity_type="notes"
            )

            # Create final output
            state["final_output"] = {
                "key_concepts": notes_output.key_concepts if notes_output else [],
                "summary": notes_output.summary if notes_output else "",
                "num_concepts": notes_output.num_concepts if notes_output else 0,
                "flashcards": [
                    {
                        "front": card.front,
                        "back": card.back,
                        "hint": card.hint
                    }
                    for card in flashcard_output.flashcards
                ] if flashcard_output else [],
                "num_flashcards": flashcard_output.num_cards if flashcard_output else 0,
                "xp_awarded": xp_amount,
                "total_xp": result.data.total_xp if result.success else 0,
                "level": result.data.current_level if result.success else 1
            }

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("NotesWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = NotesWorkflow()

        sample_notes = """
        Machine Learning Lecture Notes

        Key topics covered:
        - Supervised learning uses labeled data
        - Unsupervised learning finds patterns
        - Neural networks mimic brain structure
        - Gradient descent optimizes parameters
        """

        result = workflow.execute({
            "user_id": "test_user",
            "notes_text": sample_notes,
            "topic": "Machine Learning",
            "generate_flashcards": True
        })

        if result.success:
            print(f"✓ Notes analyzed")
            print(f"  - Concepts: {result.data['num_concepts']}")
            print(f"  - Flashcards: {result.data['num_flashcards']}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
