"""
YouTube Workflow - Video Recommendations

LangGraph workflow that orchestrates:
1. GraphAgent - Get concept context from Neo4j
2. YouTubeAgent - Search and filter videos
3. XPAgent - Award XP for completion

Returns: 3 videos (1 long, 1 medium, 1 short if available)
"""

from typing import Dict, Any
from langgraph.graph import StateGraph, END
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from workflows.base_workflow import BaseWorkflow, WorkflowState, WorkflowResult
from agents.graph_agent import GraphAgent
from agents.youtube_agent import YouTubeAgent
from agents.xp_agent import XPAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class YouTubeWorkflow(BaseWorkflow):
    """
    YouTube Workflow - Find relevant video content.

    Flow:
        START → Graph → YouTube → XP → END

    Example:
        >>> workflow = YouTubeWorkflow()
        >>> result = workflow.execute({
        ...     "user_id": "alice",
        ...     "topic": "Git Branching"
        ... })
    """

    def __init__(self):
        """Initialize YouTube workflow."""
        super().__init__(name="youtube")
        self.graph_agent = GraphAgent()
        self.youtube_agent = YouTubeAgent()
        self.xp_agent = XPAgent()

    def build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)

        # Add nodes
        workflow.add_node("graph", self._graph_node)
        workflow.add_node("youtube", self._youtube_node)
        workflow.add_node("xp", self._xp_node)

        # Define edges
        workflow.set_entry_point("graph")
        workflow.add_edge("graph", "youtube")
        workflow.add_edge("youtube", "xp")
        workflow.add_edge("xp", END)

        return workflow.compile()

    def _graph_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Graph node - Get concept context."""
        try:
            input_data = state["input_data"]
            topic = input_data.get("topic")

            # Get related concepts for better search
            result = self.graph_agent.get_related_concepts(concept_name=topic)

            if result.success:
                state["graph_output"] = result.data
            else:
                # Non-critical - continue with just the topic
                state["graph_output"] = {"related_concepts": []}

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _youtube_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """YouTube node - Search videos."""
        try:
            input_data = state["input_data"]
            topic = input_data.get("topic")

            result = self.youtube_agent.execute(
                query=topic,
                max_results=10  # Fetch 10, filter to 3
            )

            if result.success:
                state["youtube_output"] = result.data
                state["final_output"] = {
                    "topic": topic,
                    "videos": [
                        {
                            "title": video.title,
                            "url": video.url,
                            "channel": video.channel,
                            "duration_seconds": video.duration_seconds,
                            "thumbnail": video.thumbnail,
                            "category": video.category
                        }
                        for video in result.data.videos
                    ],
                    "num_videos": result.data.num_videos,
                    "xp_awarded": 20
                }
            else:
                state["error"] = f"YouTube search failed: {result.error}"

            return state
        except Exception as e:
            return self._handle_error(state, str(e))

    def _xp_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """XP node - Award experience points."""
        try:
            result = self.xp_agent.execute(
                user_id=state["user_id"],
                amount=20,  # YouTube gives 20 XP
                activity_type="youtube"
            )

            if result.success:
                state["final_output"]["total_xp"] = result.data.total_xp
                state["final_output"]["level"] = result.data.current_level

            return state
        except Exception as e:
            return self._handle_error(state, str(e))


if __name__ == "__main__":
    print("YouTubeWorkflow - Testing")
    print("=" * 70)

    try:
        workflow = YouTubeWorkflow()
        result = workflow.execute({
            "user_id": "test_user",
            "topic": "REST API Design"
        })

        if result.success:
            print(f"✓ Videos found")
            print(f"  - Topic: {result.data['topic']}")
            print(f"  - Videos: {result.data['num_videos']}")
            print(f"  - XP: {result.data['xp_awarded']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("=" * 70)
