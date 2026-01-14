"""
Similar Lab Workflow - Generate Similar Practice Lab

LangGraph workflow that orchestrates:
1. GraphAgent - Get original lab from Neo4j
2. LabAgent - Generate similar exercise using qwen2.5-coder
3. XPAgent - Award XP

Returns: New practice lab similar to the original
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


class SimilarLabWorkflow(BaseWorkflow):
    """
    Similar Lab Workflow - Generate practice variations.

    Flow:
        START → Graph → Lab (Generate) → XP → END

    Example:
        >>> workflow = SimilarLabWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "lab_name": "REST API Lab",
        ...     "difficulty": "intermediate"
        ... })
    """

    def __init__(self):
        """Initialize Similar Lab workflow."""
        super().__init__(name="similar_lab")
        self.graph_agent = GraphAgent()
        self.lab_agent = LabAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("graph", self._graph_node)
        workflow.add_node("generate", self._generate_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("graph")
        workflow.add_edge("graph", "generate")
        workflow.add_edge("generate", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _graph_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Graph node - Get original lab details."""
        try:
            input_data = state["input_data"]
            lab_name = input_data.get("lab_name")

            self.logger.info(f"Graph: Fetching original lab '{lab_name}'")

            result = self.graph_agent.get_lab_details(lab_name=lab_name)

            if result.success:
                state["graph_output"] = result.data
                self.logger.info(f"Graph: Found lab template")
            else:
                state["error"] = f"Original lab not found: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _generate_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate node - Create similar lab exercise."""
        try:
            input_data = state["input_data"]
            graph_output = state.get("graph_output", {})

            lab_name = input_data.get("lab_name")
            original_description = graph_output.get("description", "")
            original_steps = graph_output.get("steps", [])

            # Use LabAgent's code LLM to generate similar exercise
            from agents.code_llm_tool import CodeLLMTool
            code_llm = CodeLLMTool(model="qwen2.5-coder")

            prompt = f"""Generate a similar coding exercise based on this lab:

Original Lab: {lab_name}
Description: {original_description}
Steps: {len(original_steps)} steps

Create a SIMILAR but DIFFERENT exercise that:
1. Tests the same concepts
2. Has a different scenario/context
3. Maintains similar difficulty
4. Provides clear instructions

Format:
Title: [New lab title]
Description: [What to build]
Steps:
1. [Step 1]
2. [Step 2]
..."""

            response = code_llm.generate_text(prompt=prompt, temperature=0.7)

            state["lab_output"] = {"generated_lab": response}
            state["final_output"] = {
                "original_lab": lab_name,
                "new_lab": response,
                "difficulty": input_data.get("difficulty", "intermediate"),
                "xp_awarded": 45
            }

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award XP for practice."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=45,  # Similar lab gives 45 XP
                activity_type="similar_lab"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("SimilarLabWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = SimilarLabWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "lab_name": "Azure Functions HTTP Trigger",
            "difficulty": "intermediate"
        })

        if result.success:
            print(f"✓ Similar lab generated")
            print(f"  - Original: {result.data['original_lab']}")
            print(f"  - New lab: {result.data['new_lab'][:100]}...")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
