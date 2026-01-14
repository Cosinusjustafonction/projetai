"""
Dashboard Agent - User Statistics and Progress Agent

This agent aggregates user statistics from MongoDB including XP, progress,
completed activities, and mastery levels for dashboard display.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.mongodb_tools import StatsTool
from utils.logger import get_logger

logger = get_logger(__name__)


class DashboardInput(BaseModel):
    """Input for dashboard data."""
    user_id: str = Field(..., description="User ID")
    time_range: int = Field(default=7, description="Days to look back for stats")


class DashboardOutput(BaseModel):
    """Output for dashboard display."""
    user_id: str
    total_xp: int
    current_level: int
    streak_days: int
    activities_completed: int
    courses_in_progress: List[str]
    recent_activities: List[Dict[str, Any]]
    xp_trend: List[Dict[str, Any]]  # Daily XP for charts


class DashboardAgent(BaseAgent):
    """
    Dashboard Agent for aggregating user statistics.

    Collects XP, progress, activities, and trends from MongoDB
    for dashboard visualization.

    Example:
        >>> agent = DashboardAgent()
        >>> result = agent.execute(user_id="alice_student")
        >>> print(f"Level: {result.data.current_level}")
        >>> print(f"XP: {result.data.total_xp}")
        >>> print(f"Streak: {result.data.streak_days} days")
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Dashboard Agent."""
        super().__init__(config)
        self.stats_tool = StatsTool()
        self.logger.info("DashboardAgent initialized")

    def execute(
        self,
        user_id: str,
        time_range: int = 7
    ) -> AgentResponse:
        """
        Aggregate user statistics for dashboard.

        Args:
            user_id: User ID
            time_range: Days to look back (default: 7)

        Returns:
            AgentResponse containing DashboardOutput with stats
        """
        try:
            # Validate input
            dashboard_input = DashboardInput(
                user_id=user_id,
                time_range=time_range
            )

            self.log_execution("Fetching dashboard stats", {"user_id": user_id})

            # Get user stats from MongoDB
            user_stats = self.stats_tool.get_user_stats(user_id)

            total_xp = user_stats.get("total_xp", 0)
            current_level = self._calculate_level(total_xp)

            # Get recent activities
            recent_activities = self.stats_tool.get_recent_activities(
                user_id=user_id,
                limit=10
            )

            # Calculate streak
            streak_days = self._calculate_streak(user_id)

            # Get XP trend for charts
            xp_trend = self._get_xp_trend(user_id, time_range)

            # Get courses in progress
            courses = self.stats_tool.get_user_courses(user_id)

            # Create output
            output = DashboardOutput(
                user_id=user_id,
                total_xp=total_xp,
                current_level=current_level,
                streak_days=streak_days,
                activities_completed=len(recent_activities),
                courses_in_progress=courses,
                recent_activities=recent_activities,
                xp_trend=xp_trend
            )

            return self._success_response(
                data=output,
                metadata={
                    "user_id": user_id,
                    "time_range": time_range
                }
            )

        except Exception as e:
            self.logger.error(f"DashboardAgent error: {str(e)}")
            return self.handle_exception(e)

    def _calculate_level(self, total_xp: int) -> int:
        """Calculate level from XP (same formula as XPAgent)."""
        import math
        if total_xp <= 0:
            return 1
        return int(math.sqrt(total_xp / 50)) + 1

    def _calculate_streak(self, user_id: str) -> int:
        """Calculate consecutive days of activity."""
        # Simplified - get from MongoDB or calculate
        return self.stats_tool.get_streak(user_id)

    def _get_xp_trend(self, user_id: str, days: int) -> List[Dict[str, Any]]:
        """Get daily XP for trend chart."""
        return self.stats_tool.get_xp_by_day(user_id, days)


if __name__ == "__main__":
    print("DashboardAgent - Testing")
    print("=" * 70)

    try:
        agent = DashboardAgent()
        print("✓ DashboardAgent initialized")

        result = agent.execute(user_id="alice_student", time_range=7)

        if result.success:
            print(f"✓ Stats fetched")
            print(f"  - XP: {result.data.total_xp}")
            print(f"  - Level: {result.data.current_level}")
            print(f"  - Streak: {result.data.streak_days} days")
            print(f"  - Activities: {result.data.activities_completed}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("\n" + "=" * 70)
    print("DashboardAgent tests completed")
