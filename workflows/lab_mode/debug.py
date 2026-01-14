"""
Debug Workflow - Debug User's Lab Code

LangGraph workflow that orchestrates:
1. LabAgent - Debug code using qwen2.5-coder
2. XPAgent - Award XP for seeking help

Returns: Error analysis and fix suggestions
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.lab_agent import LabAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class DebugWorkflow(BaseWorkflow):
    """
    Debug Workflow - Help debug user's lab code.

    Flow:
        START → Lab (Debug) → XP → END

    Example:
        >>> workflow = DebugWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "lab_name": "Python Functions Lab",
        ...     "code": "def hello():\\n  print('hello'",
        ...     "error": "SyntaxError: unexpected EOF"
        ... })
    """

    def __init__(self):
        """Initialize Debug workflow."""
        super().__init__(name="debug")
        self.lab_agent = LabAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("debug", self._debug_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("debug")
        workflow.add_edge("debug", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _debug_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Debug node - Analyze and fix code."""
        try:
            input_data = state["input_data"]
            lab_name = input_data.get("lab_name")
            code = input_data.get("code")
            error = input_data.get("error")

            self.logger.info(f"Debug: Analyzing code for '{lab_name}'")

            result = self.lab_agent.debug_code(
                lab_name=lab_name,
                code=code,
                error=error
            )

            if result.success:
                state["lab_output"] = result.data
                state["final_output"] = {
                    "lab_name": lab_name,
                    "analysis": result.data.response,
                    "original_code": code,
                    "original_error": error,
                    "xp_awarded": 15
                }
            else:
                state["error"] = f"Debug failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP for seeking help."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=15,  # Debug help gives 15 XP
                activity_type="debug_help"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("DebugWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = DebugWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "lab_name": "Python Basics Lab",
            "code": "def greet(name):\\n  print(f'Hello {name}'",
            "error": "SyntaxError: unexpected EOF while parsing"
        })

        if result.success:
            print(f"✓ Debug analysis complete")
            print(f"  - Lab: {result.data['lab_name']}")
            print(f"  - Analysis: {result.data['analysis'][:80]}...")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
