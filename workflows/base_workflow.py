"""
Base Workflow - Foundation for LangGraph Workflows

Provides common patterns and utilities for all workflows.
"""

from typing import Dict, Any, List, Optional, TypedDict, Callable
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import get_logger

logger = get_logger(__name__)


class WorkflowState(TypedDict):
    """Base state for all workflows."""
    user_id: str
    # Input data
    input_data: Dict[str, Any]
    # Output from each node
    rag_output: Optional[Any]
    graph_output: Optional[Any]
    course_output: Optional[Any]
    xp_output: Optional[Any]
    dashboard_output: Optional[Any]
    youtube_output: Optional[Any]
    qcm_output: Optional[Any]
    flashcard_output: Optional[Any]
    practice_output: Optional[Any]
    notes_output: Optional[Any]
    lab_output: Optional[Any]
    planner_output: Optional[Any]
    # Final result
    final_output: Optional[Any]
    # Error tracking
    error: Optional[str]


class WorkflowResult(BaseModel):
    """Standard workflow result format."""
    success: bool = Field(..., description="Workflow success status")
    data: Any = Field(default=None, description="Final workflow output")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class BaseWorkflow:
    """
    Base class for LangGraph workflows.

    Provides common utilities for building and executing workflows.
    """

    def __init__(self, name: str):
        """Initialize workflow."""
        self.name = name
        self.logger = get_logger(f"workflow.{name}")
        self.graph = None

    def build_graph(self) -> StateGraph:
        """Build the LangGraph StateGraph. Must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement build_graph()")

    def execute(self, input_data: Dict[str, Any]) -> WorkflowResult:
        """
        Execute the workflow.

        Args:
            input_data: Input data for the workflow

        Returns:
            WorkflowResult with success status and data
        """
        try:
            self.logger.info(f"Executing workflow: {self.name}")

            # Build graph if not already built
            if self.graph is None:
                self.graph = self.build_graph()

            # Initialize state
            initial_state = {
                "user_id": input_data.get("user_id", "anonymous"),
                "input_data": input_data,
                "rag_output": None,
                "graph_output": None,
                "course_output": None,
                "xp_output": None,
                "dashboard_output": None,
                "youtube_output": None,
                "qcm_output": None,
                "flashcard_output": None,
                "practice_output": None,
                "notes_output": None,
                "lab_output": None,
                "planner_output": None,
                "final_output": None,
                "error": None
            }

            # Execute graph
            final_state = self.graph.invoke(initial_state)

            # Check for errors
            if final_state.get("error"):
                return WorkflowResult(
                    success=False,
                    error=final_state["error"],
                    metadata={"workflow": self.name}
                )

            # Return success
            return WorkflowResult(
                success=True,
                data=final_state.get("final_output"),
                metadata={
                    "workflow": self.name,
                    "user_id": final_state.get("user_id")
                }
            )

        except Exception as e:
            self.logger.error(f"Workflow {self.name} failed: {str(e)}")
            return WorkflowResult(
                success=False,
                error=str(e),
                metadata={"workflow": self.name}
            )

    def _handle_error(self, state: Dict[str, Any], error: str) -> Dict[str, Any]:
        """Handle errors in workflow nodes."""
        self.logger.error(f"Error in {self.name}: {error}")
        state["error"] = error
        return state

    def _create_node(self, agent_class, state_key: str) -> Callable:
        """
        Create a workflow node from an agent.

        Args:
            agent_class: Agent class to instantiate
            state_key: Key in state to store agent output

        Returns:
            Node function for LangGraph
        """
        def node_function(state: Dict[str, Any]) -> Dict[str, Any]:
            try:
                # Instantiate agent
                agent = agent_class()

                # Execute agent (agents handle their own input extraction)
                result = self._execute_agent(agent, state)

                # Store result in state
                if result.success:
                    state[state_key] = result.data
                else:
                    state["error"] = result.error

                return state

            except Exception as e:
                return self._handle_error(state, str(e))

        return node_function

    def _execute_agent(self, agent, state: Dict[str, Any]):
        """
        Execute an agent with state data.
        Must be overridden by subclass to provide agent-specific logic.
        """
        raise NotImplementedError("Subclasses must implement _execute_agent()")


if __name__ == "__main__":
    print("BaseWorkflow - Foundation for LangGraph workflows")
    print("=" * 70)
    print("✓ Provides WorkflowState TypedDict")
    print("✓ Provides WorkflowResult model")
    print("✓ Base class for building workflows")
    print("✓ Error handling utilities")
    print("=" * 70)
