"""
QCM Workflow - Multiple Choice Questions

LangGraph workflow that orchestrates:
1. RAGAgent - Retrieve relevant content
2. QCMAgent - Generate 10 questions
3. [User answers externally]
4. QCMAgent - Check answers
5. XPAgent - Award XP based on score

Returns: Questions, then accepts answers and provides feedback
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.rag_agent import RAGAgent
from agents.qcm_agent import QCMAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class QCMWorkflow(BaseWorkflow):
    """
    QCM Workflow - Generate and grade multiple choice questions.

    Flow (Generation):
        START → RAG → QCM_Generate → END

    Flow (Grading):
        START → QCM_Check → XP → END

    Example:
        >>> workflow = QCMWorkflow()
        >>> # Generate questions
        >>> result = workflow.generate_questions({
        ...     "topic": "SQL Joins",
        ...     "num_questions": 10
        ... })
        >>> # Check answers later
        >>> result = workflow.check_answers({
        ...     "user_id": "alice",
        ...     "questions": questions,
        ...     "user_answers": [0, 2, 1, 3, ...]
        ... })
    """

    def __init__(self):
        """Initialize QCM workflow."""
        super().__init__(name="qcm")
        self.rag_agent = RAGAgent()
        self.qcm_agent = QCMAgent()
        self.xp_agent = XPAgent()

    def generate_questions(self, input_data: Dict[str, Any]) -> WorkflowResult:
        """Generate QCM questions."""
        try:
            # Build graph for question generation
            workflow = StateGraph(WorkflowState)
            workflow.add_node("rag", self._rag_node)
            workflow.add_node("qcm", self._qcm_generate_node)

            workflow.set_entry_point("rag")
            workflow.add_edge("rag", "qcm")
            workflow.add_edge("qcm", END)

            self.graph = workflow.compile()

            # Execute
            return self.execute(input_data)

        except Exception as e:
            return WorkflowResult(success=False, error=str(e))

    def check_answers(self, input_data: Dict[str, Any]) -> WorkflowResult:
        """Check user answers and award XP."""
        try:
            # Build graph for answer checking
            workflow = StateGraph(WorkflowState)
            workflow.add_node("check", self._qcm_check_node)
            workflow.add_node("xp", self._xp_node)

            workflow.set_entry_point("check")
            workflow.add_edge("check", "xp")
            workflow.add_edge("xp", END)

            self.graph = workflow.compile()

            # Execute
            return self.execute(input_data)

        except Exception as e:
            return WorkflowResult(success=False, error=str(e))

    def build_graph(self) -> StateGraph:
        """Default graph (generation)."""
        workflow = StateGraph(WorkflowState)
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("qcm", self._qcm_generate_node)
        workflow.set_entry_point("rag")
        workflow.add_edge("rag", "qcm")
        workflow.add_edge("qcm", END)
        return workflow.compile()

    def _rag_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """RAG node - Retrieve content for questions."""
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

    def _qcm_generate_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """QCM node - Generate questions."""
        try:
            input_data = state["input_data"]
            rag_output = state.get("rag_output")
            context = rag_output.combined_context if rag_output else None

            result = self.qcm_agent.generate_questions(
                topic=input_data.get("topic"),
                context=context,
                num_questions=input_data.get("num_questions", 10),
                difficulty=input_data.get("difficulty", "intermediate")
            )

            if result.success:
                state["qcm_output"] = result.data
                state["final_output"] = {
                    "topic": input_data.get("topic"),
                    "questions": [
                        {
                            "question": q.question,
                            "choices": q.choices,
                            "correct_answer": q.correct_answer,
                            "explanation": q.explanation
                        }
                        for q in result.data.questions
                    ],
                    "num_questions": result.data.num_questions
                }
            else:
                state["error"] = f"QCM generation failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _qcm_check_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """QCM check node - Grade answers."""
        try:
            input_data = state["input_data"]
            questions = input_data.get("questions", [])
            user_answers = input_data.get("user_answers", [])

            result = self.qcm_agent.check_answers(
                questions=questions,
                user_answers=user_answers
            )

            if result.success:
                state["qcm_output"] = result.data
                state["final_output"] = {
                    "correct_count": result.data.correct_count,
                    "total_questions": result.data.total_questions,
                    "score_percentage": result.data.score_percentage,
                    "feedback": result.data.feedback,
                    "xp_awarded": result.data.xp_earned
                }
            else:
                state["error"] = f"Answer checking failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP based on score."""
        try:
            qcm_output = state.get("qcm_output")
            xp_earned = qcm_output.xp_earned if qcm_output else 0

            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=xp_earned,
                activity_type="qcm"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("QCMWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = QCMWorkflow()

        # Test question generation
        result = workflow.generate_questions({
            "topic": "Python Lists",
            "num_questions": 10
        })

        if result.success:
            print(f"✓ Questions generated")
            print(f"  - Topic: {result.data['topic']}")
            print(f"  - Questions: {result.data['num_questions']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
