"""
XP Agent - Experience Points Management Agent

This agent manages user XP (experience points), tracks activities,
calculates levels, and handles XP rewards for various actions.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.mongodb_tools import XPUpdateTool
from utils.logger import get_logger

logger = get_logger(__name__)


class XPInput(BaseModel):
    """Input model for XP Agent."""
    user_id: str = Field(..., description="User ID")
    amount: int = Field(..., description="XP amount to award", gt=0)
    activity_type: str = Field(..., description="Type of activity")
    description: Optional[str] = Field(default="", description="Activity description")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class XPOutput(BaseModel):
    """Output model for XP Agent."""
    user_id: str = Field(..., description="User ID")
    xp_awarded: int = Field(..., description="XP amount awarded")
    total_xp: int = Field(..., description="User's total XP")
    previous_level: int = Field(..., description="Level before XP award")
    current_level: int = Field(..., description="Level after XP award")
    leveled_up: bool = Field(..., description="Whether user leveled up")
    activity_type: str = Field(..., description="Type of activity")


class XPAgent(BaseAgent):
    """
    XP Agent for managing user experience points.

    Awards XP for activities, tracks progress, calculates levels,
    and handles level-up events.

    Level calculation:
    - Level 1: 0-99 XP
    - Level 2: 100-249 XP
    - Level 3: 250-499 XP
    - Formula: level = floor(sqrt(total_xp / 50)) + 1

    Example:
        >>> agent = XPAgent()
        >>> result = agent.execute(
        ...     user_id="user123",
        ...     amount=25,
        ...     activity_type="deep_dive",
        ...     description="Learned about serverless computing"
        ... )
        >>> print(f"New level: {result.data.current_level}")
    """

    # XP thresholds for levels
    LEVEL_FORMULA_DIVISOR = 50

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize XP Agent.

        Args:
            config: Optional agent configuration
        """
        super().__init__(config)
        self.xp_tool = XPUpdateTool()
        self.logger.info("XPAgent initialized with XPUpdateTool")

    def execute(
        self,
        user_id: str,
        amount: int,
        activity_type: str,
        description: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentResponse:
        """
        Award XP to a user for an activity.

        Args:
            user_id: User ID
            amount: XP amount to award (must be positive)
            activity_type: Type of activity (e.g., "quiz", "deep_dive", "flashcard")
            description: Activity description
            metadata: Additional metadata (course, topic, etc.)

        Returns:
            AgentResponse containing XPOutput with level information

        Example:
            >>> agent = XPAgent()
            >>> result = agent.execute(
            ...     user_id="alice_student",
            ...     amount=50,
            ...     activity_type="quiz",
            ...     description="Completed cloud computing quiz",
            ...     metadata={"course": "Cloud Computing", "score": 10}
            ... )
        """
        try:
            # Validate input
            xp_input = XPInput(
                user_id=user_id,
                amount=amount,
                activity_type=activity_type,
                description=description,
                metadata=metadata
            )

            self.log_execution(
                "Awarding XP",
                {
                    "user_id": user_id,
                    "amount": amount,
                    "activity_type": activity_type
                }
            )

            # Get current user XP before update
            current_stats = self.xp_tool.get_user_xp(user_id)
            previous_total = current_stats.get("total_xp", 0)
            previous_level = self._calculate_level(previous_total)

            # Award XP
            result = self.xp_tool.add_xp(
                user_id=user_id,
                amount=amount,
                activity_type=activity_type,
                description=description,
                metadata=metadata or {}
            )

            new_total = result.get("total_xp", previous_total + amount)
            current_level = self._calculate_level(new_total)
            leveled_up = current_level > previous_level

            self.logger.info(
                f"Awarded {amount} XP to {user_id}. Total: {new_total} (Level {current_level})"
            )

            if leveled_up:
                self.logger.info(f"🎉 User {user_id} leveled up! {previous_level} → {current_level}")

            # Create output
            output = XPOutput(
                user_id=user_id,
                xp_awarded=amount,
                total_xp=new_total,
                previous_level=previous_level,
                current_level=current_level,
                leveled_up=leveled_up,
                activity_type=activity_type
            )

            return self._success_response(
                data=output,
                metadata={
                    "user_id": user_id,
                    "leveled_up": leveled_up,
                    "activity_type": activity_type,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )

        except Exception as e:
            self.logger.error(f"XPAgent error: {str(e)}")
            return self.handle_exception(e)

    def _calculate_level(self, total_xp: int) -> int:
        """
        Calculate user level from total XP.

        Formula: level = floor(sqrt(total_xp / 50)) + 1

        Args:
            total_xp: Total XP amount

        Returns:
            User level (minimum 1)
        """
        import math
        if total_xp <= 0:
            return 1
        level = int(math.sqrt(total_xp / self.LEVEL_FORMULA_DIVISOR)) + 1
        return level

    def get_xp_for_level(self, target_level: int) -> int:
        """
        Calculate minimum XP required for a target level.

        Args:
            target_level: Target level

        Returns:
            Minimum XP required
        """
        if target_level <= 1:
            return 0
        return ((target_level - 1) ** 2) * self.LEVEL_FORMULA_DIVISOR

    def get_progress_to_next_level(self, user_id: str) -> AgentResponse:
        """
        Get user's progress toward next level.

        Args:
            user_id: User ID

        Returns:
            AgentResponse with progress information

        Example:
            >>> agent = XPAgent()
            >>> result = agent.get_progress_to_next_level("user123")
            >>> print(f"Progress: {result.data['percentage']}%")
        """
        try:
            stats = self.xp_tool.get_user_xp(user_id)
            total_xp = stats.get("total_xp", 0)
            current_level = self._calculate_level(total_xp)
            next_level = current_level + 1

            current_level_xp = self.get_xp_for_level(current_level)
            next_level_xp = self.get_xp_for_level(next_level)

            xp_for_current = total_xp - current_level_xp
            xp_needed = next_level_xp - current_level_xp
            percentage = (xp_for_current / xp_needed * 100) if xp_needed > 0 else 100

            progress_data = {
                "current_level": current_level,
                "next_level": next_level,
                "total_xp": total_xp,
                "xp_for_current_level": xp_for_current,
                "xp_needed_for_next": xp_needed - xp_for_current,
                "percentage": round(percentage, 1)
            }

            return self._success_response(
                data=progress_data,
                metadata={"user_id": user_id}
            )

        except Exception as e:
            return self.handle_exception(e)


# XP Reward Constants (can be moved to config/constants.py later)
XP_REWARDS = {
    "deep_dive": 25,
    "summary": 10,
    "flashcard_create": 15,
    "flashcard_review": 5,
    "qcm_question": 5,
    "qcm_perfect": 20,
    "practice_exercise": 15,
    "lab_step": 10,
    "lab_complete": 50,
    "notes_upload": 20,
    "youtube_watch": 5,
    "daily_streak": 10
}


if __name__ == "__main__":
    # Test XPAgent
    print("XPAgent - Testing")
    print("=" * 70)

    try:
        # Initialize agent
        agent = XPAgent()
        print("✓ XPAgent initialized successfully")

        # Test 1: Award XP
        print("\n--- Test 1: Award XP for deep dive ---")
        result = agent.execute(
            user_id="test_user_123",
            amount=25,
            activity_type="deep_dive",
            description="Learned about serverless computing",
            metadata={"course": "Cloud Computing", "topic": "Serverless"}
        )

        if result.success:
            print(f"✓ XP awarded successfully")
            print(f"  - XP awarded: {result.data.xp_awarded}")
            print(f"  - Total XP: {result.data.total_xp}")
            print(f"  - Level: {result.data.previous_level} → {result.data.current_level}")
            print(f"  - Leveled up: {result.data.leveled_up}")
        else:
            print(f"✗ XP award failed: {result.error}")

        # Test 2: Award more XP (test level up)
        print("\n--- Test 2: Award more XP (test level up) ---")
        result2 = agent.execute(
            user_id="test_user_123",
            amount=100,
            activity_type="quiz",
            description="Perfect score on quiz"
        )

        if result2.success:
            print(f"✓ Additional XP awarded")
            print(f"  - Total XP: {result2.data.total_xp}")
            print(f"  - Current level: {result2.data.current_level}")
            print(f"  - Leveled up: {'🎉 YES!' if result2.data.leveled_up else 'No'}")
        else:
            print(f"✗ Failed: {result2.error}")

        # Test 3: Check progress to next level
        print("\n--- Test 3: Progress to next level ---")
        result3 = agent.get_progress_to_next_level("test_user_123")

        if result3.success:
            print(f"✓ Progress calculated")
            print(f"  - Current level: {result3.data['current_level']}")
            print(f"  - Progress: {result3.data['percentage']}%")
            print(f"  - XP needed: {result3.data['xp_needed_for_next']}")
        else:
            print(f"✗ Failed: {result3.error}")

        # Test 4: Display XP rewards reference
        print("\n--- XP Rewards Reference ---")
        print("Standard XP amounts for activities:")
        for activity, xp in sorted(XP_REWARDS.items()):
            print(f"  - {activity}: {xp} XP")

    except Exception as e:
        print(f"✗ Test failed with error: {str(e)}")

    print("\n" + "=" * 70)
    print("XPAgent tests completed")
