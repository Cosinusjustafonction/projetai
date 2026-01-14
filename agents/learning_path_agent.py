"""
Learning Path Agent - Generates personalized learning paths with Duolingo-style nodes

This agent creates structured learning journeys based on course materials,
organizing content into lessons, quizzes, practices, and milestones.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import sys
import os
import json
import uuid
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from agents.rag_agent import RAGAgent
from tools.llm_tool import LLMTool

logger = logging.getLogger(__name__)


class NodeContent(BaseModel):
    """Content for a learning path node."""
    lesson_text: Optional[str] = None  # For lesson nodes - full lesson content
    quiz_questions: Optional[List[Dict[str, Any]]] = None  # For quiz nodes
    practice_exercises: Optional[List[Dict[str, Any]]] = None  # For practice nodes
    milestone_summary: Optional[str] = None  # For milestone nodes - what was achieved


class LearningPathNode(BaseModel):
    """A single node in the learning path."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str
    description: str
    type: str = Field(..., description="lesson, quiz, practice, milestone")
    status: str = Field(default="locked", description="locked, available, completed")
    xp_reward: int = Field(default=10)
    position: Dict[str, int] = Field(default_factory=lambda: {"x": 0, "y": 0})
    dependencies: List[str] = Field(default_factory=list)
    content_topic: Optional[str] = None
    difficulty: str = Field(default="intermediate")
    content: Optional[NodeContent] = None  # Actual content for this node


class LearningPath(BaseModel):
    """Complete learning path structure."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    course_id: str
    course_name: str
    nodes: List[LearningPathNode]
    current_node_id: str
    total_xp: int
    earned_xp: int = 0
    progress_percentage: float = 0.0


class LearningPathInput(BaseModel):
    """Input for learning path generation."""
    course_id: str
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    difficulty: str = Field(default="intermediate")
    num_nodes: int = Field(default=10, ge=5, le=30)


class LearningPathAgent(BaseAgent):
    """
    Learning Path Agent for generating personalized learning journeys.
    
    Creates Duolingo-style learning paths with:
    - Lesson nodes for new content
    - Quiz nodes for testing knowledge
    - Practice nodes for skill reinforcement
    - Milestone nodes for achievements
    
    Example:
        >>> agent = LearningPathAgent()
        >>> result = agent.generate_path(
        ...     course_id="course123",
        ...     course_name="Machine Learning",
        ...     difficulty="intermediate"
        ... )
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Learning Path Agent."""
        super().__init__(config)
        self.llm = LLMTool()
        self.rag_agent = RAGAgent()
        self.logger.info("LearningPathAgent initialized")
    
    def execute(self, *args, **kwargs) -> AgentResponse:
        """Execute learning path generation."""
        return self.generate_path(**kwargs)
    
    def generate_path(
        self,
        course_id: str,
        course_name: Optional[str] = None,
        material_ids: Optional[List[str]] = None,
        difficulty: str = "intermediate",
        num_nodes: int = 10
    ) -> AgentResponse:
        """
        Generate a learning path for a course.
        
        Args:
            course_id: Course identifier
            course_name: Optional course name for context
            material_ids: Optional list of specific material IDs to focus on
            difficulty: Target difficulty level
            num_nodes: Number of nodes to generate
            
        Returns:
            AgentResponse with LearningPath data
        """
        try:
            self.log_execution("Generating learning path", {
                "course_id": course_id,
                "difficulty": difficulty,
                "num_nodes": num_nodes
            })
            
            # Get course content via RAG
            rag_result = self.rag_agent.search(
                query=f"main topics concepts syllabus outline {course_name or ''}",
                course_id=course_id,
                top_k=10
            )
            
            context = rag_result.combined_text if rag_result.num_chunks > 0 else ""
            
            # Generate learning path structure using LLM
            system_prompt = """You are an expert curriculum designer creating engaging learning paths.
Design paths like Duolingo - progressive, gamified, and motivating.
Each node should build on previous knowledge and include complete content."""

            prompt = f"""Create a learning path with exactly {num_nodes} nodes for this course.

Course: {course_name or course_id}
Difficulty: {difficulty}

{"Course Content Context:" + chr(10) + context if context else "Create a general learning path for this topic."}

Generate a JSON array of learning nodes. Each node MUST have complete content:

For LESSON nodes:
- title, description, type: "lesson"
- content_topic: specific topic
- lesson_content: Full lesson text (2-3 paragraphs with key concepts, examples, and explanations)

For QUIZ nodes:
- title, description, type: "quiz"  
- content_topic: topic being tested
- quiz_questions: Array of 3-5 questions, each with: question, options (array of 4), correct_answer (index 0-3), explanation

For PRACTICE nodes:
- title, description, type: "practice"
- content_topic: topic to practice
- practice_exercises: Array of 2-3 exercises, each with: task, hints (array), solution

For MILESTONE nodes:
- title, description, type: "milestone"
- content_topic: milestone theme
- milestone_summary: Summary of what was achieved, congratulations message

Common fields for all:
- xp_reward: XP points (10 for lessons, 20 for quizzes, 15 for practice, 30 for milestones)
- difficulty: "beginner", "intermediate", or "advanced"

Rules:
1. Start with a "lesson" introducing basics
2. Pattern: lesson -> lesson -> quiz -> practice -> milestone (repeat)
3. Each lesson should be comprehensive (not just titles)
4. Make it progressively harder
5. End with a final "milestone"

Return ONLY a valid JSON array, no other text."""

            response = self.llm.generate(prompt=prompt, system_prompt=system_prompt)
            
            # Parse LLM response
            nodes = self._parse_nodes_from_response(response.content, num_nodes)
            
            # Set node statuses and dependencies
            for i, node in enumerate(nodes):
                node.position = {"x": 0, "y": i}
                if i == 0:
                    node.status = "available"
                    node.dependencies = []
                else:
                    node.status = "locked"
                    node.dependencies = [nodes[i-1].id]
            
            # Calculate total XP
            total_xp = sum(node.xp_reward for node in nodes)
            
            # Create learning path
            learning_path = LearningPath(
                course_id=course_id,
                course_name=course_name or course_id,
                nodes=nodes,
                current_node_id=nodes[0].id if nodes else "",
                total_xp=total_xp,
                earned_xp=0,
                progress_percentage=0.0
            )
            
            return self._success_response(data=learning_path.model_dump())
            
        except Exception as e:
            return self.handle_exception(e)
    
    def _parse_nodes_from_response(self, text: str, expected_count: int) -> List[LearningPathNode]:
        """Parse learning path nodes from LLM response."""
        nodes = []
        
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\[[\s\S]*\]', text)
            if json_match:
                json_str = json_match.group()
                
                # Log original JSON length
                logger.info(f"Found JSON array, length: {len(json_str)} chars")
                
                # Try to repair common JSON issues
                json_str = self._repair_json(json_str)
                
                logger.info(f"After repair, length: {len(json_str)} chars")
                
                try:
                    parsed = json.loads(json_str)
                    logger.info(f"Successfully parsed {len(parsed)} nodes from JSON")
                except json.JSONDecodeError as parse_error:
                    # Log the error location for debugging
                    logger.error(f"JSON parse error: {parse_error}")
                    logger.error(f"Error at position {parse_error.pos}, showing context:")
                    start = max(0, parse_error.pos - 100)
                    end = min(len(json_str), parse_error.pos + 50)
                    logger.error(f"Context around error: ...{json_str[start:end]}...")
                    raise
                
                for item in parsed:
                    node_type = item.get("type", "lesson")
                    
                    # Parse content based on node type
                    content = None
                    if node_type == "lesson":
                        content = NodeContent(
                            lesson_text=item.get("lesson_content", item.get("content", ""))
                        )
                    elif node_type == "quiz":
                        content = NodeContent(
                            quiz_questions=item.get("quiz_questions", [])
                        )
                    elif node_type == "practice":
                        content = NodeContent(
                            practice_exercises=item.get("practice_exercises", [])
                        )
                    elif node_type == "milestone":
                        content = NodeContent(
                            milestone_summary=item.get("milestone_summary", "Congratulations on your progress!")
                        )
                    
                    node = LearningPathNode(
                        title=item.get("title", "Lesson"),
                        description=item.get("description", "Complete this section"),
                        type=node_type,
                        xp_reward=item.get("xp_reward", 10),
                        content_topic=item.get("content_topic", item.get("title")),
                        difficulty=item.get("difficulty", "intermediate"),
                        content=content
                    )
                    nodes.append(node)
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"Failed to parse JSON, creating default nodes: {e}")
        
        # If parsing failed or not enough nodes, create defaults
        if len(nodes) < expected_count:
            default_types = ["lesson", "quiz", "practice", "milestone"]
            for i in range(len(nodes), expected_count):
                node_type = default_types[i % len(default_types)]
                if i == expected_count - 1:
                    node_type = "milestone"
                    
                nodes.append(LearningPathNode(
                    title=f"Unit {i + 1}",
                    description=f"Complete unit {i + 1} of the course",
                    type=node_type,
                    xp_reward=15 if node_type == "lesson" else 20 if node_type == "quiz" else 25 if node_type == "milestone" else 10,
                    content_topic=f"Topic {i + 1}",
                    difficulty="intermediate"
                ))
        
        return nodes[:expected_count]
    
    def _repair_json(self, json_str: str) -> str:
        """Attempt to repair common JSON issues from LLM output."""
        import re
        
        # Remove any markdown code block markers
        json_str = re.sub(r'```json\s*', '', json_str)
        json_str = re.sub(r'```\s*$', '', json_str)
        json_str = re.sub(r'^```\s*', '', json_str)
        
        # Replace literal newlines and tabs with escaped versions for JSON
        json_str = json_str.replace('\r\n', '\\n')
        json_str = json_str.replace('\r', '\\n')
        json_str = json_str.replace('\n', '\\n')
        json_str = json_str.replace('\t', '\\t')
        
        # Remove other control characters
        json_str = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', ' ', json_str)
        
        # Fix double-escaped newlines
        json_str = json_str.replace('\\\\n', '\\n')
        
        # Fix trailing commas before ] or } (multiple passes for nested cases)
        for _ in range(5):
            json_str = re.sub(r',(\s*[\]\}])', r'\1', json_str)
        
        # Fix missing commas between objects
        json_str = re.sub(r'\}(\s*)\{', r'},\1{', json_str)
        
        # Try to fix truncated JSON by closing brackets
        open_brackets = json_str.count('[') - json_str.count(']')
        open_braces = json_str.count('{') - json_str.count('}')
        
        # Count quotes (excluding escaped ones)
        quote_count = len(re.findall(r'(?<!\\)"', json_str))
        
        # If we have unclosed structures, try to close them
        if open_brackets > 0 or open_braces > 0 or quote_count % 2 != 0:
            logger.warning(f"Detected incomplete JSON: brackets={open_brackets}, braces={open_braces}, quotes_odd={quote_count % 2}")
            
            # Find the last complete object and truncate there
            last_complete = -1
            for pattern in ['},', '}]', '"}', '"}']: 
                pos = json_str.rfind(pattern)
                if pos > last_complete:
                    last_complete = pos
            
            if last_complete > 0:
                json_str = json_str[:last_complete + 2]
                
                # Recount after truncation
                open_brackets = json_str.count('[') - json_str.count(']')
                open_braces = json_str.count('{') - json_str.count('}')
                
                # Add closing brackets/braces
                json_str += '}' * max(0, open_braces)
                json_str += ']' * max(0, open_brackets)
        
        # Final cleanup
        json_str = re.sub(r',(\s*[\]\}])', r'\1', json_str)
        
        return json_str
    
    def complete_node(
        self,
        learning_path: LearningPath,
        node_id: str,
        score: Optional[float] = None
    ) -> AgentResponse:
        """
        Mark a node as completed and unlock the next one.
        
        Args:
            learning_path: Current learning path
            node_id: ID of the node to complete
            score: Optional score for quiz/practice nodes
            
        Returns:
            AgentResponse with updated path and XP earned
        """
        try:
            # Find the node
            node_idx = None
            for i, node in enumerate(learning_path.nodes):
                if node.id == node_id:
                    node_idx = i
                    break
            
            if node_idx is None:
                return self._error_response(f"Node {node_id} not found")
            
            node = learning_path.nodes[node_idx]
            
            if node.status == "completed":
                return self._error_response("Node already completed")
            
            if node.status == "locked":
                return self._error_response("Node is locked")
            
            # Calculate XP (bonus for high scores)
            xp_earned = node.xp_reward
            if score and score > 0.8:
                xp_earned = int(xp_earned * 1.5)
            
            # Update node status
            node.status = "completed"
            learning_path.earned_xp += xp_earned
            
            # Unlock next node
            next_node_id = None
            if node_idx + 1 < len(learning_path.nodes):
                next_node = learning_path.nodes[node_idx + 1]
                next_node.status = "available"
                learning_path.current_node_id = next_node.id
                next_node_id = next_node.id
            
            # Update progress
            completed_count = sum(1 for n in learning_path.nodes if n.status == "completed")
            learning_path.progress_percentage = (completed_count / len(learning_path.nodes)) * 100
            
            return self._success_response(data={
                "xp_earned": xp_earned,
                "next_node_id": next_node_id,
                "progress_percentage": learning_path.progress_percentage,
                "learning_path": learning_path.model_dump()
            })
            
        except Exception as e:
            return self.handle_exception(e)


if __name__ == "__main__":
    print("LearningPathAgent - Testing")
    print("=" * 70)
    
    try:
        agent = LearningPathAgent()
        print("✓ LearningPathAgent initialized")
        
        result = agent.generate_path(
            course_id="test-course",
            course_name="Introduction to Python",
            difficulty="beginner",
            num_nodes=5
        )
        
        if result.success:
            print(f"✓ Learning path generated")
            path = result.data
            print(f"  - Nodes: {len(path['nodes'])}")
            print(f"  - Total XP: {path['total_xp']}")
            for node in path['nodes']:
                print(f"    • {node['title']} ({node['type']}) - {node['xp_reward']} XP")
        else:
            print(f"✗ Failed: {result.error}")
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    print("\n" + "=" * 70)
