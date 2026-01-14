"""
Step-by-Step Lab Workflow - Guided Lab Walkthrough

LangGraph workflow that orchestrates:
1. GraphAgent - Fetch lab steps from Neo4j
2. LabAgent - Provide step-by-step guidance
3. XPAgent - Award XP on completion

Returns: Detailed step-by-step instructions for lab completion
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.graph_agent import GraphAgent
from agents.lab_agent import LabAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class StepByStepWorkflow(BaseWorkflow):
    """
    Step-by-Step Lab Workflow - Guide users through lab exercises.

    Flow:
        START → Graph → Lab → XP → END

    Example:
        >>> workflow = StepByStepWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "lab_name": "Azure Functions Lab"
        ... })
    """

    def __init__(self):
        """Initialize Step-by-Step workflow."""
        super().__init__(name="step_by_step")
        self.graph_agent = GraphAgent()
        self.lab_agent = LabAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("graph", self._graph_node)
        workflow.add_node("lab", self._lab_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("graph")
        workflow.add_edge("graph", "lab")
        workflow.add_edge("lab", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _graph_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Graph node - Fetch lab steps from Neo4j."""
        try:
            input_data = state["input_data"]
            lab_name = input_data.get("lab_name")

            self.logger.info(f"Graph: Fetching steps for lab '{lab_name}'")

            # Get lab details from Neo4j
            result = self.graph_agent.get_lab_details(lab_name=lab_name)

            if result.success:
                state["graph_output"] = result.data
                self.logger.info(f"Graph: Found {len(result.data.get('steps', []))} steps")
            else:
                state["error"] = f"Lab not found: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _lab_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Lab node - Provide step-by-step guidance."""
        try:
            input_data = state["input_data"]
            graph_output = state.get("graph_output", {})
            lab_name = input_data.get("lab_name")

            result = self.lab_agent.get_lab_steps(lab_name=lab_name)

            if result.success:
                state["lab_output"] = result.data
                state["final_output"] = {
                    "lab_name": lab_name,
                    "steps": result.data.steps,
                    "num_steps": len(result.data.steps),
                    "description": graph_output.get("description", ""),
                    "xp_awarded": 60
                }
            else:
                state["error"] = f"Lab guidance failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP for lab completion."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=60,  # Lab completion gives 60 XP
                activity_type="lab_completion"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("StepByStepWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = StepByStepWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "lab_name": "Azure Serverless Functions"
        })

        if result.success:
            print(f"✓ Lab steps retrieved")
            print(f"  - Lab: {result.data['lab_name']}")
            print(f"  - Steps: {result.data['num_steps']}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
