"""
YouTube Agent - Educational Video Recommendation Agent

This agent searches for educational videos on YouTube and returns
recommendations optimized for learning. Returns 3 videos: 1 long (>15min),
1 medium (5-15min), and 1 short (<5min) when available.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.youtube_api_tool import YouTubeAPITool
from utils.logger import get_logger

logger = get_logger(__name__)


class YouTubeInput(BaseModel):
    """Input model for YouTube Agent."""
    query: str = Field(..., description="Search query for videos")
    max_results: int = Field(default=10, description="Max results to fetch for filtering")
    prefer_channels: Optional[List[str]] = Field(default=None, description="Preferred channel names")


class Video(BaseModel):
    """Video information model."""
    title: str
    channel: str
    url: str
    duration_seconds: int
    duration_category: str  # "short", "medium", "long"
    thumbnail_url: str
    view_count: Optional[int] = None
    published_date: Optional[str] = None


class YouTubeOutput(BaseModel):
    """Output model for YouTube Agent."""
    query: str = Field(..., description="Search query used")
    videos: List[Video] = Field(..., description="Recommended videos")
    total_found: int = Field(..., description="Total videos found")
    has_long: bool = Field(default=False, description="Has long video (>15min)")
    has_medium: bool = Field(default=False, description="Has medium video (5-15min)")
    has_short: bool = Field(default=False, description="Has short video (<5min)")


class YouTubeAgent(BaseAgent):
    """
    YouTube Agent for finding educational videos.

    Searches YouTube and returns 3 optimized recommendations:
    - 1 long video (>15 minutes) - for deep dives
    - 1 medium video (5-15 minutes) - for overviews
    - 1 short video (<5 minutes) - for quick reviews

    If exact distribution unavailable, returns best available videos.

    Example:
        >>> agent = YouTubeAgent()
        >>> result = agent.execute(
        ...     query="serverless computing tutorial",
        ...     max_results=15
        ... )
        >>> for video in result.data.videos:
        ...     print(f"{video.title} ({video.duration_category})")
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize YouTube Agent.

        Args:
            config: Optional agent configuration
        """
        super().__init__(config)
        self.youtube_tool = YouTubeAPITool()
        self.logger.info("YouTubeAgent initialized with YouTubeAPITool")

    def execute(
        self,
        query: str,
        max_results: int = 10,
        prefer_channels: Optional[List[str]] = None
    ) -> AgentResponse:
        """
        Search for educational videos on YouTube.

        Returns 3 videos optimized by duration: 1 long, 1 medium, 1 short.

        Args:
            query: Search query
            max_results: Max videos to fetch for filtering (default: 10)
            prefer_channels: Optional list of preferred channel names

        Returns:
            AgentResponse containing YouTubeOutput with video recommendations

        Example:
            >>> agent = YouTubeAgent()
            >>> result = agent.execute("machine learning basics")
            >>> print(f"Found {len(result.data.videos)} videos")
        """
        try:
            # Validate input
            youtube_input = YouTubeInput(
                query=query,
                max_results=max_results,
                prefer_channels=prefer_channels
            )

            self.log_execution(
                "Searching YouTube",
                {"query": query, "max_results": max_results}
            )

            # Search YouTube
            search_results = self.youtube_tool.search_videos(
                query=query,
                max_results=max_results
            )

            if not search_results:
                return self._error_response(
                    error="No videos found for query",
                    metadata={"query": query}
                )

            self.logger.info(f"Found {len(search_results)} videos")

            # Convert to Video models and categorize by duration
            videos_by_category = {
                "short": [],  # <5 min (300s)
                "medium": [],  # 5-15 min (300-900s)
                "long": []  # >15 min (900s+)
            }

            for video_data in search_results:
                duration = video_data.get("duration_seconds", 0)
                category = self._categorize_duration(duration)

                video = Video(
                    title=video_data.get("title", ""),
                    channel=video_data.get("channel", ""),
                    url=video_data.get("url", ""),
                    duration_seconds=duration,
                    duration_category=category,
                    thumbnail_url=video_data.get("thumbnail", ""),
                    view_count=video_data.get("view_count"),
                    published_date=video_data.get("published_at")
                )

                videos_by_category[category].append(video)

            # Select optimal distribution: 1 long, 1 medium, 1 short
            selected_videos = self._select_optimal_videos(videos_by_category)

            self.logger.info(f"Selected {len(selected_videos)} videos")

            # Create output
            output = YouTubeOutput(
                query=query,
                videos=selected_videos,
                total_found=len(search_results),
                has_long=any(v.duration_category == "long" for v in selected_videos),
                has_medium=any(v.duration_category == "medium" for v in selected_videos),
                has_short=any(v.duration_category == "short" for v in selected_videos)
            )

            return self._success_response(
                data=output,
                metadata={
                    "query": query,
                    "total_found": len(search_results),
                    "selected": len(selected_videos),
                    "distribution": {
                        "long": len(videos_by_category["long"]),
                        "medium": len(videos_by_category["medium"]),
                        "short": len(videos_by_category["short"])
                    }
                }
            )

        except Exception as e:
            self.logger.error(f"YouTubeAgent error: {str(e)}")
            return self.handle_exception(e)

    def _categorize_duration(self, seconds: int) -> str:
        """
        Categorize video duration.

        Args:
            seconds: Video duration in seconds

        Returns:
            Category: "short" (<5min), "medium" (5-15min), or "long" (>15min)
        """
        if seconds < 300:  # < 5 minutes
            return "short"
        elif seconds <= 900:  # 5-15 minutes
            return "medium"
        else:  # > 15 minutes
            return "long"

    def _select_optimal_videos(
        self,
        videos_by_category: Dict[str, List[Video]]
    ) -> List[Video]:
        """
        Select optimal video distribution: 1 long, 1 medium, 1 short.

        If exact distribution unavailable, flexibly select best available.

        Args:
            videos_by_category: Videos categorized by duration

        Returns:
            List of selected videos (up to 3)
        """
        selected = []

        # Try to get 1 from each category (optimal)
        for category in ["long", "medium", "short"]:
            if videos_by_category[category]:
                # Pick the first (usually most relevant from YouTube API)
                selected.append(videos_by_category[category][0])

        # If we don't have 3 videos yet, fill with what's available
        if len(selected) < 3:
            all_remaining = []
            for category in ["long", "medium", "short"]:
                all_remaining.extend(videos_by_category[category][1:])  # Skip first (already selected)

            # Add remaining videos until we have 3
            while len(selected) < 3 and all_remaining:
                selected.append(all_remaining.pop(0))

        return selected[:3]  # Ensure max 3 videos


if __name__ == "__main__":
    # Test YouTubeAgent
    print("YouTubeAgent - Testing")
    print("=" * 70)

    try:
        # Initialize agent
        agent = YouTubeAgent()
        print("✓ YouTubeAgent initialized successfully")

        # Test 1: Search for videos
        print("\n--- Test 1: Search 'python tutorial' ---")
        result = agent.execute(
            query="python tutorial for beginners",
            max_results=15
        )

        if result.success:
            print(f"✓ Search successful")
            print(f"  - Total found: {result.data.total_found}")
            print(f"  - Selected: {len(result.data.videos)}")
            print(f"  - Distribution:")
            print(f"    - Long (>15min): {result.data.has_long}")
            print(f"    - Medium (5-15min): {result.data.has_medium}")
            print(f"    - Short (<5min): {result.data.has_short}")

            print(f"\n  Videos:")
            for i, video in enumerate(result.data.videos, 1):
                mins = video.duration_seconds // 60
                print(f"    {i}. [{video.duration_category.upper()}] {video.title[:50]}...")
                print(f"       {mins}min - {video.channel}")
                print(f"       {video.url}")
        else:
            print(f"✗ Search failed: {result.error}")

        # Test 2: Technical topic
        print("\n--- Test 2: Search 'serverless computing' ---")
        result2 = agent.execute(
            query="serverless computing explained",
            max_results=10
        )

        if result2.success:
            print(f"✓ Search successful")
            print(f"  - Selected {len(result2.data.videos)} videos")
            for video in result2.data.videos:
                print(f"    - {video.duration_category}: {video.title[:40]}...")
        else:
            print(f"✗ Search failed: {result2.error}")

        # Test 3: Academic topic
        print("\n--- Test 3: Search 'machine learning' ---")
        result3 = agent.execute(
            query="machine learning introduction",
            max_results=12
        )

        if result3.success:
            print(f"✓ Search successful")
            print(f"  - Metadata: {result3.metadata['distribution']}")
        else:
            print(f"✗ Search failed: {result3.error}")

    except Exception as e:
        print(f"✗ Test failed with error: {str(e)}")

    print("\n" + "=" * 70)
    print("YouTubeAgent tests completed")
