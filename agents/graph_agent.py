"""
Graph Agent - Knowledge Graph Query Agent

This agent queries the Neo4j knowledge graph to retrieve concept relationships,
prerequisites, learning paths, and related concepts.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from tools.graph_query_tool import GraphQueryTool
from utils.logger import get_logger

logger = get_logger(__name__)


class GraphInput(BaseModel):
    """Input model for Graph Agent."""
    concept_name: str = Field(..., description="Name of the concept to query")
    include_prerequisites: bool = Field(default=True, description="Include prerequisites")
    include_related: bool = Field(default=True, description="Include related concepts")
    recursive_prereqs: bool = Field(default=False, description="Get all levels of prerequisites")


class GraphOutput(BaseModel):
    """Output model for Graph Agent."""
    concept: str = Field(..., description="Concept that was queried")
    prerequisites: List[Dict[str, Any]] = Field(default_factory=list, description="Prerequisite concepts")
    related_concepts: List[Dict[str, Any]] = Field(default_factory=list, description="Related concepts")
    course: Optional[str] = Field(default=None, description="Course this concept belongs to")
    module: Optional[str] = Field(default=None, description="Module this concept belongs to")
    difficulty: Optional[str] = Field(default=None, description="Difficulty level")


class GraphAgent(BaseAgent):
    """
    Graph Agent for querying the Neo4j knowledge graph.

    Retrieves concept relationships, prerequisites, and learning paths
    to enhance user understanding of topic dependencies.

    Example:
        >>> agent = GraphAgent()
        >>> result = agent.execute(
        ...     concept_name="Serverless Functions",
        ...     include_prerequisites=True,
        ...     include_related=True
        ... )
        >>> print(result.data.prerequisites)
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize Graph Agent.

        Args:
            config: Optional agent configuration
        """
        super().__init__(config)
        self.graph_tool = GraphQueryTool()
        self.logger.info("GraphAgent initialized with GraphQueryTool")

    def execute(
        self,
        concept_name: str,
        include_prerequisites: bool = True,
        include_related: bool = True,
        recursive_prereqs: bool = False
    ) -> AgentResponse:
        """
        Execute graph query to retrieve concept information.

        Args:
            concept_name: Name of the concept to query
            include_prerequisites: Include prerequisite concepts (default: True)
            include_related: Include related concepts (default: True)
            recursive_prereqs: Get all levels of prerequisites (default: False)

        Returns:
            AgentResponse containing GraphOutput with concept relationships

        Example:
            >>> agent = GraphAgent()
            >>> result = agent.execute("Neural Networks", recursive_prereqs=True)
            >>> if result.success:
            ...     print(f"Found {len(result.data.prerequisites)} prerequisites")
        """
        try:
            # Validate input
            graph_input = GraphInput(
                concept_name=concept_name,
                include_prerequisites=include_prerequisites,
                include_related=include_related,
                recursive_prereqs=recursive_prereqs
            )

            self.log_execution(
                "Querying knowledge graph",
                {
                    "concept": concept_name,
                    "include_prerequisites": include_prerequisites,
                    "include_related": include_related
                }
            )

            # Get concept details
            concept_details = self.graph_tool.get_concept_details(concept_name)

            if not concept_details:
                return self._error_response(
                    error=f"Concept '{concept_name}' not found in knowledge graph",
                    metadata={"concept_name": concept_name}
                )

            # Get prerequisites if requested
            prerequisites = []
            if include_prerequisites:
                prereqs = self.graph_tool.get_prerequisites(
                    concept_name=concept_name,
                    include_indirect=recursive_prereqs
                )
                prerequisites = [
                    {
                        "name": prereq.get("name", ""),
                        "difficulty": prereq.get("difficulty", ""),
                        "depth": prereq.get("depth", 1),
                        "description": prereq.get("description", "")
                    }
                    for prereq in prereqs
                ]

            self.logger.info(f"Found {len(prerequisites)} prerequisites for '{concept_name}'")

            # Get related concepts if requested
            related_concepts = []
            if include_related:
                related = self.graph_tool.get_related_concepts(concept_name)
                related_concepts = [
                    {
                        "name": rel.get("name", ""),
                        "relationship": rel.get("relationship", "RELATED_TO"),
                        "difficulty": rel.get("difficulty", ""),
                        "description": rel.get("description", "")
                    }
                    for rel in related
                ]

            self.logger.info(f"Found {len(related_concepts)} related concepts for '{concept_name}'")

            # Create output
            output = GraphOutput(
                concept=concept_name,
                prerequisites=prerequisites,
                related_concepts=related_concepts,
                course=concept_details.get("course"),
                module=concept_details.get("module"),
                difficulty=concept_details.get("difficulty")
            )

            return self._success_response(
                data=output,
                metadata={
                    "concept": concept_name,
                    "num_prerequisites": len(prerequisites),
                    "num_related": len(related_concepts),
                    "recursive": recursive_prereqs
                }
            )

        except Exception as e:
            self.logger.error(f"GraphAgent error: {str(e)}")
            return self.handle_exception(e)

    def get_learning_path(
        self,
        target_concept: str,
        current_knowledge: Optional[List[str]] = None
    ) -> AgentResponse:
        """
        Generate a learning path to reach a target concept.

        Args:
            target_concept: The concept the user wants to learn
            current_knowledge: List of concepts the user already knows

        Returns:
            AgentResponse with ordered list of concepts to learn

        Example:
            >>> agent = GraphAgent()
            >>> result = agent.get_learning_path(
            ...     "Deep Learning",
            ...     current_knowledge=["Calculus", "Python"]
            ... )
        """
        try:
            self.log_execution(
                "Generating learning path",
                {"target": target_concept, "known": current_knowledge}
            )

            # Get learning path from graph tool
            path = self.graph_tool.get_learning_path(
                target_concept=target_concept,
                known_concepts=current_knowledge or []
            )

            learning_path = [
                {
                    "concept": step.get("concept", ""),
                    "order": step.get("order", 0),
                    "estimated_hours": step.get("estimated_hours", 1),
                    "difficulty": step.get("difficulty", "beginner")
                }
                for step in path
            ]

            return self._success_response(
                data={"path": learning_path, "total_concepts": len(learning_path)},
                metadata={
                    "target": target_concept,
                    "path_length": len(learning_path)
                }
            )

        except Exception as e:
            return self.handle_exception(e)


if __name__ == "__main__":
    # Test GraphAgent
    print("GraphAgent - Testing")
    print("=" * 70)

    try:
        # Initialize agent
        agent = GraphAgent()
        print("✓ GraphAgent initialized successfully")

        # Test 1: Get concept with prerequisites
        print("\n--- Test 1: Query 'Serverless Functions' ---")
        result = agent.execute(
            concept_name="Serverless Functions",
            include_prerequisites=True,
            include_related=True
        )

        if result.success:
            print(f"✓ Query successful")
            print(f"  - Concept: {result.data.concept}")
            print(f"  - Course: {result.data.course}")
            print(f"  - Module: {result.data.module}")
            print(f"  - Difficulty: {result.data.difficulty}")
            print(f"  - Prerequisites: {len(result.data.prerequisites)}")

            if result.data.prerequisites:
                print(f"\n  Prerequisites:")
                for prereq in result.data.prerequisites[:3]:
                    print(f"    - {prereq['name']} (depth: {prereq['depth']})")

            print(f"  - Related concepts: {len(result.data.related_concepts)}")
            if result.data.related_concepts:
                print(f"\n  Related:")
                for rel in result.data.related_concepts[:3]:
                    print(f"    - {rel['name']} ({rel['relationship']})")
        else:
            print(f"✗ Query failed: {result.error}")

        # Test 2: Recursive prerequisites
        print("\n--- Test 2: Recursive prerequisites ---")
        result2 = agent.execute(
            concept_name="Gaussian Discriminant Analysis",
            include_prerequisites=True,
            include_related=False,
            recursive_prereqs=True
        )

        if result2.success:
            print(f"✓ Recursive query successful")
            print(f"  - Total prerequisites: {len(result2.data.prerequisites)}")

            if result2.data.prerequisites:
                # Group by depth
                by_depth = {}
                for prereq in result2.data.prerequisites:
                    depth = prereq.get('depth', 1)
                    if depth not in by_depth:
                        by_depth[depth] = []
                    by_depth[depth].append(prereq['name'])

                for depth in sorted(by_depth.keys()):
                    print(f"  - Depth {depth}: {', '.join(by_depth[depth][:3])}")
        else:
            print(f"✗ Query failed: {result2.error}")

        # Test 3: Learning path
        print("\n--- Test 3: Generate learning path ---")
        result3 = agent.get_learning_path(
            target_concept="Neural Networks",
            current_knowledge=["Python", "Calculus"]
        )

        if result3.success:
            print(f"✓ Learning path generated")
            print(f"  - Total steps: {result3.data['total_concepts']}")

            if result3.data['path']:
                print(f"\n  Learning path:")
                for step in result3.data['path'][:5]:
                    print(f"    {step['order']}. {step['concept']} ({step['difficulty']})")
        else:
            print(f"✗ Path generation failed: {result3.error}")

    except Exception as e:
        print(f"✗ Test failed with error: {str(e)}")

    print("\n" + "=" * 70)
    print("GraphAgent tests completed")
