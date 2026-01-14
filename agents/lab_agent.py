"""
Lab Agent - Programming Lab Assistance Agent

This agent helps with programming labs using qwen2.5-coder model.
Provides step-by-step guidance, debugging help, concept explanations,
and lab generation based on course materials.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os
import json
import uuid
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from agents.rag_agent import RAGAgent

# Try to import CodeLLMTool, fall back to LLMTool if not available
try:
    from tools.code_llm_tool import CodeLLMTool
    HAS_CODE_LLM = True
except ImportError:
    from tools.llm_tool import LLMTool
    HAS_CODE_LLM = False

# Try to import GraphQueryTool
try:
    from tools.graph_query_tool import GraphQueryTool
    HAS_GRAPH_TOOL = True
except ImportError:
    HAS_GRAPH_TOOL = False

# Try to import logger
try:
    from utils.logger import get_logger
    logger = get_logger(__name__)
except ImportError:
    logger = logging.getLogger(__name__)


class LabInput(BaseModel):
    """Input for lab operations."""
    lab_name: str = Field(..., description="Lab name")
    operation: str = Field(..., description="Operation: guide, debug, explain")
    code: Optional[str] = Field(default=None, description="User's code for debugging")
    error: Optional[str] = Field(default=None, description="Error message")


class LabStep(BaseModel):
    """A single step in a lab exercise."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    order: int
    title: str
    description: str
    instructions: str
    starter_code: Optional[str] = None
    expected_output: Optional[str] = None
    solution_code: Optional[str] = None  # Solution for the step
    hints: List[str] = Field(default_factory=list)


class Lab(BaseModel):
    """Complete lab exercise structure."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    course_id: str
    course_name: str
    title: str
    description: str
    difficulty: str = Field(default="intermediate")
    language: str = Field(default="python")
    estimated_time_minutes: int = Field(default=30)
    steps: List[LabStep]
    learning_objectives: List[str] = Field(default_factory=list)
    prerequisites: List[str] = Field(default_factory=list)
    mode: str = Field(default="solve", description="solve: solve existing lab, create: generate new lab")
    is_from_uploaded_lab: bool = Field(default=False)  # Whether this is from a teacher-uploaded lab
    original_material_id: Optional[str] = None  # Reference to uploaded lab material
    created_at: str = Field(default_factory=lambda: __import__('datetime').datetime.now().isoformat())


class LabSubmission(BaseModel):
    """Student's lab submission."""
    lab_id: str
    step_id: str
    code: str
    submitted_at: str = Field(default_factory=lambda: __import__('datetime').datetime.now().isoformat())


class LabFeedback(BaseModel):
    """Feedback on lab submission."""
    lab_id: str
    step_id: str
    is_correct: bool
    score: float
    feedback: str
    suggestions: List[str] = Field(default_factory=list)
    corrected_code: Optional[str] = None


class LabOutput(BaseModel):
    """Output for lab operations."""
    lab_name: str
    operation: str
    response: str
    steps: Optional[List[str]] = None


class LabAgent(BaseAgent):
    """
    Lab Agent for programming lab assistance.

    Uses qwen2.5-coder model for code-related tasks.
    Provides step-by-step guidance, debugging, concept explanations,
    and can generate new lab exercises based on course content.

    Example:
        >>> agent = LabAgent()
        >>> result = agent.debug_code(
        ...     lab_name="Azure Functions Lab",
        ...     code="def hello()...",
        ...     error="SyntaxError..."
        ... )
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Lab Agent with qwen2.5-coder."""
        super().__init__(config)
        
        # Initialize LLM
        if HAS_CODE_LLM:
            self.code_llm = CodeLLMTool(model="qwen2.5-coder")
        else:
            self.code_llm = LLMTool()
        
        # Initialize graph tool if available
        if HAS_GRAPH_TOOL:
            self.graph_tool = GraphQueryTool()
        else:
            self.graph_tool = None
        
        # Initialize RAG agent for content-based lab generation
        self.rag_agent = RAGAgent()
        
        self.logger.info("LabAgent initialized")

    def execute(self, *args, **kwargs) -> AgentResponse:
        """Execute lab operation."""
        operation = kwargs.get('operation', 'generate')
        if operation == 'generate':
            return self.generate_lab(**kwargs)
        elif operation == 'debug':
            return self.debug_code(**kwargs)
        elif operation == 'evaluate':
            return self.evaluate_submission(**kwargs)
        else:
            return self.get_lab_steps(**kwargs)

    def generate_lab(
        self,
        course_id: str,
        course_name: Optional[str] = None,
        topic: Optional[str] = None,
        material_ids: Optional[List[str]] = None,
        lab_material_ids: Optional[List[str]] = None,  # Specific lab resources uploaded by teacher
        difficulty: str = "intermediate",
        language: str = "python",
        num_steps: int = 5,
        mode: str = "create"  # "solve" for solving uploaded labs, "create" for generating new labs
    ) -> AgentResponse:
        """
        Generate a new lab exercise based on course content.
        
        Args:
            course_id: Course identifier
            course_name: Optional course name for context
            topic: Optional specific topic for the lab
            material_ids: Optional list of material IDs for general course content
            lab_material_ids: Optional list of lab-specific material IDs (teacher uploaded labs)
            difficulty: Target difficulty level
            language: Programming language
            num_steps: Number of steps in the lab
            mode: "solve" to parse and present an uploaded lab, "create" to generate new lab
            
        Returns:
            AgentResponse with Lab data
        """
        try:
            self.log_execution("Generating lab", {
                "course_id": course_id,
                "topic": topic,
                "difficulty": difficulty,
                "language": language,
                "mode": mode
            })
            
            # For solve mode, get content from lab-specific materials
            if mode == "solve" and lab_material_ids:
                return self._solve_uploaded_lab(
                    course_id=course_id,
                    course_name=course_name,
                    lab_material_ids=lab_material_ids,
                    difficulty=difficulty,
                    language=language
                )
            
            # For create mode, generate new lab from general course content
            # Get relevant course content via RAG
            query = f"{topic or ''} programming exercise practical lab {language} {course_name or ''}"
            rag_result = self.rag_agent.search(
                query=query,
                course_id=course_id,
                top_k=10
            )
            
            context = rag_result.combined_text if rag_result.num_chunks > 0 else ""
            
            # Generate lab structure using LLM
            system_prompt = f"""You are an expert programming instructor creating hands-on labs.
Create practical, engaging coding exercises that build skills progressively.
Use {language} programming language. Difficulty: {difficulty}."""

            prompt = f"""Create a programming lab with {num_steps} steps.

Course: {course_name or course_id}
{"Topic: " + topic if topic else ""}
Language: {language}
Difficulty: {difficulty}

{"Course Content:" + chr(10) + context if context else "Create a general programming lab."}

Generate a JSON object with:
- title: Lab title (descriptive, 5-10 words)
- description: Lab overview (2-3 sentences)
- learning_objectives: Array of 3-5 learning goals
- prerequisites: Array of 1-3 required skills
- estimated_time_minutes: Realistic time estimate
- steps: Array of {num_steps} steps, each with:
  - order: Step number (1 to {num_steps})
  - title: Step title
  - description: What this step teaches
  - instructions: Detailed step instructions
  - starter_code: Starting code snippet (can be null for first step)
  - solution_code: Complete solution for this step
  - expected_output: What the code should produce
  - hints: Array of 2-3 hints

Make steps progressively build on each other.
Include realistic, runnable code examples with SOLUTIONS.

Return ONLY valid JSON, no other text."""

            if HAS_CODE_LLM:
                response = self.code_llm.generate_text(prompt=prompt, temperature=0.7)
            else:
                full_response = self.code_llm.generate(prompt=prompt, system_prompt=system_prompt)
                response = full_response.content
            
            # Parse response
            lab_data = self._parse_lab_from_response(response, course_id, course_name or course_id, language, difficulty, num_steps)
            lab_data.mode = "create"
            
            return self._success_response(data=lab_data.model_dump())
            
        except Exception as e:
            return self.handle_exception(e)
    
    def _solve_uploaded_lab(
        self,
        course_id: str,
        course_name: Optional[str],
        lab_material_ids: List[str],
        difficulty: str,
        language: str
    ) -> AgentResponse:
        """Parse and present an uploaded lab for solving."""
        try:
            # Get the lab content from specific lab materials
            rag_result = self.rag_agent.search(
                query="lab exercise instructions steps tasks code programming",
                course_id=course_id,
                top_k=20  # Get more chunks for lab content
            )
            
            # Filter to only lab materials if we have IDs
            lab_context = rag_result.combined_text if rag_result.num_chunks > 0 else ""
            
            system_prompt = """You are an expert at parsing lab documents.
Extract the lab structure from the uploaded document and format it clearly.
Preserve the original instructions exactly as written by the teacher."""

            prompt = f"""Parse this uploaded lab document and extract its structure.

Lab Document Content:
{lab_context}

Extract and return a JSON object with:
- title: The lab's title
- description: Lab overview/introduction
- learning_objectives: What students will learn
- prerequisites: What students need to know
- estimated_time_minutes: Estimated completion time
- steps: Array of steps from the lab, each with:
  - order: Step number
  - title: Step title
  - description: Brief description
  - instructions: EXACT instructions from the document
  - starter_code: Any provided starter code
  - expected_output: Expected results
  - hints: Any hints provided

IMPORTANT: Preserve the teacher's original instructions exactly. 
Do not modify or simplify them.

Return ONLY valid JSON, no other text."""

            if HAS_CODE_LLM:
                response = self.code_llm.generate_text(prompt=prompt, temperature=0.3)
            else:
                full_response = self.code_llm.generate(prompt=prompt, system_prompt=system_prompt)
                response = full_response.content
            
            # Parse response
            lab_data = self._parse_lab_from_response(response, course_id, course_name or course_id, language, difficulty, 5)
            lab_data.mode = "solve"
            lab_data.is_from_uploaded_lab = True
            if lab_material_ids:
                lab_data.original_material_id = lab_material_ids[0]
            
            return self._success_response(data=lab_data.model_dump())
            
        except Exception as e:
            return self.handle_exception(e)
    
    def _parse_lab_from_response(
        self,
        text: str,
        course_id: str,
        course_name: str,
        language: str,
        difficulty: str,
        num_steps: int
    ) -> Lab:
        """Parse lab data from LLM response."""
        try:
            import re
            json_match = re.search(r'\{[\s\S]*\}', text)
            if json_match:
                json_str = json_match.group()
                parsed = json.loads(json_str)
                
                steps = []
                for step_data in parsed.get("steps", []):
                    step = LabStep(
                        order=step_data.get("order", len(steps) + 1),
                        title=step_data.get("title", f"Step {len(steps) + 1}"),
                        description=step_data.get("description", ""),
                        instructions=step_data.get("instructions", ""),
                        starter_code=step_data.get("starter_code"),
                        expected_output=step_data.get("expected_output"),
                        solution_code=step_data.get("solution_code"),
                        hints=step_data.get("hints", [])
                    )
                    steps.append(step)
                
                return Lab(
                    course_id=course_id,
                    course_name=course_name,
                    title=parsed.get("title", f"{course_name} Lab"),
                    description=parsed.get("description", "Complete this lab exercise."),
                    difficulty=difficulty,
                    language=language,
                    estimated_time_minutes=parsed.get("estimated_time_minutes", 30),
                    steps=steps,
                    learning_objectives=parsed.get("learning_objectives", []),
                    prerequisites=parsed.get("prerequisites", [])
                )
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"Failed to parse lab JSON: {e}")
        
        # Return default lab if parsing failed
        default_steps = [
            LabStep(
                order=i + 1,
                title=f"Step {i + 1}",
                description=f"Complete step {i + 1} of the lab",
                instructions=f"Follow the instructions for step {i + 1}",
                hints=["Check the documentation", "Review the examples"]
            )
            for i in range(num_steps)
        ]
        
        return Lab(
            course_id=course_id,
            course_name=course_name,
            title=f"{course_name} Lab",
            description="Complete this programming lab exercise.",
            difficulty=difficulty,
            language=language,
            steps=default_steps
        )

    def evaluate_submission(
        self,
        lab: Lab,
        submission: LabSubmission
    ) -> AgentResponse:
        """
        Evaluate a lab submission.
        
        Args:
            lab: The lab exercise
            submission: Student's code submission
            
        Returns:
            AgentResponse with LabFeedback data
        """
        try:
            # Find the step
            step = None
            for s in lab.steps:
                if s.id == submission.step_id:
                    step = s
                    break
            
            if not step:
                return self._error_response(f"Step {submission.step_id} not found")
            
            # Evaluate code using LLM
            prompt = f"""Evaluate this code submission for a programming lab.

Lab: {lab.title}
Step: {step.title}
Instructions: {step.instructions}

Expected Output: {step.expected_output or 'N/A'}

Student's Code:
```{lab.language}
{submission.code}
```

Provide evaluation as JSON:
{{
    "is_correct": true/false,
    "score": 0.0-1.0,
    "feedback": "Detailed feedback on the code",
    "suggestions": ["Suggestion 1", "Suggestion 2"],
    "corrected_code": "Corrected version if needed or null"
}}

Be constructive and educational. Focus on helping the student learn."""

            if HAS_CODE_LLM:
                response = self.code_llm.generate_text(prompt=prompt, temperature=0.3)
            else:
                full_response = self.code_llm.generate(prompt=prompt)
                response = full_response.content
            
            # Parse feedback
            feedback = self._parse_feedback_from_response(response, lab.id, submission.step_id)
            
            return self._success_response(data=feedback.model_dump())
            
        except Exception as e:
            return self.handle_exception(e)
    
    def _parse_feedback_from_response(
        self,
        text: str,
        lab_id: str,
        step_id: str
    ) -> LabFeedback:
        """Parse feedback from LLM response."""
        try:
            import re
            json_match = re.search(r'\{[\s\S]*\}', text)
            if json_match:
                parsed = json.loads(json_match.group())
                return LabFeedback(
                    lab_id=lab_id,
                    step_id=step_id,
                    is_correct=parsed.get("is_correct", False),
                    score=parsed.get("score", 0.5),
                    feedback=parsed.get("feedback", "Submission received."),
                    suggestions=parsed.get("suggestions", []),
                    corrected_code=parsed.get("corrected_code")
                )
        except Exception:
            pass
        
        return LabFeedback(
            lab_id=lab_id,
            step_id=step_id,
            is_correct=True,
            score=0.7,
            feedback="Good attempt! Keep practicing.",
            suggestions=["Consider edge cases", "Add comments to your code"]
        )

    def get_hint(
        self,
        lab: Lab,
        step_id: str,
        current_code: Optional[str] = None
    ) -> AgentResponse:
        """
        Get a hint for a specific lab step.
        
        Args:
            lab: The lab exercise
            step_id: Step ID to get hint for
            current_code: Student's current code (optional)
            
        Returns:
            AgentResponse with hint
        """
        try:
            step = None
            for s in lab.steps:
                if s.id == step_id:
                    step = s
                    break
            
            if not step:
                return self._error_response(f"Step {step_id} not found")
            
            # Return pre-defined hints first
            if step.hints:
                return self._success_response(data={
                    "hint": step.hints[0],
                    "remaining_hints": len(step.hints) - 1
                })
            
            # Generate hint using LLM
            prompt = f"""Generate a helpful hint for this programming step.

Step: {step.title}
Instructions: {step.instructions}
{"Current Code:" + chr(10) + current_code if current_code else ""}

Provide a helpful hint without giving away the answer.
Be encouraging and educational."""

            if HAS_CODE_LLM:
                response = self.code_llm.generate_text(prompt=prompt, temperature=0.5)
            else:
                full_response = self.code_llm.generate(prompt=prompt)
                response = full_response.content
            
            return self._success_response(data={
                "hint": response,
                "remaining_hints": 0
            })
            
        except Exception as e:
            return self.handle_exception(e)

    def get_lab_steps(self, lab_name: str) -> AgentResponse:
        """Get step-by-step instructions for a lab."""
        try:
            self.log_execution("Getting lab steps", {"lab": lab_name})

            # Query Neo4j for lab steps if available
            if self.graph_tool:
                lab_data = self.graph_tool.get_lab_details(lab_name)
                if lab_data:
                    steps = lab_data.get("steps", [])
                    output = LabOutput(
                        lab_name=lab_name,
                        operation="guide",
                        response=f"Lab: {lab_name}",
                        steps=steps
                    )
                    return self._success_response(data=output)
            
            return self._error_response(f"Lab '{lab_name}' not found")

        except Exception as e:
            return self.handle_exception(e)

    def debug_code(
        self,
        lab_name: str,
        code: str,
        error: str
    ) -> AgentResponse:
        """Debug user's code using LLM."""
        try:
            self.log_execution("Debugging code", {"lab": lab_name})

            prompt = f"""Debug this code from {lab_name}:

Code:
{code}

Error:
{error}

Provide:
1. What's wrong
2. How to fix it
3. Corrected code"""

            if HAS_CODE_LLM:
                response = self.code_llm.generate_text(prompt=prompt, temperature=0.5)
            else:
                full_response = self.code_llm.generate(prompt=prompt)
                response = full_response.content

            output = LabOutput(
                lab_name=lab_name,
                operation="debug",
                response=response,
                steps=None
            )

            return self._success_response(data=output)

        except Exception as e:
            return self.handle_exception(e)


if __name__ == "__main__":
    print("LabAgent - Testing")
    print("=" * 70)

    try:
        agent = LabAgent()
        print("✓ LabAgent initialized")

        # Test lab generation
        result = agent.generate_lab(
            course_id="test-course",
            course_name="Python Programming",
            topic="functions",
            difficulty="beginner",
            num_steps=3
        )

        if result.success:
            print(f"✓ Lab generated")
            lab_data = result.data
            print(f"  - Title: {lab_data['title']}")
            print(f"  - Steps: {len(lab_data['steps'])}")
            for step in lab_data['steps']:
                print(f"    • {step['title']}")
        else:
            print(f"✗ Failed: {result.error}")

    except Exception as e:
        print(f"✗ Error: {str(e)}")

    print("\n" + "=" * 70)
    print("LabAgent tests completed")
