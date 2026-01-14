"""
Mock Exam Agent - Generates comprehensive mock exams for course assessment

This agent creates timed exams with various question types,
grading capabilities, and detailed feedback.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import sys
import os
import json
import uuid
import logging
import re
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, AgentResponse, AgentConfig
from agents.rag_agent import RAGAgent
from tools.llm_tool import LLMTool

logger = logging.getLogger(__name__)


class ExamSubQuestion(BaseModel):
    """A sub-question part (a, b, c, etc.) within a main question."""
    part: str = Field(default="a")  # a, b, c, i, ii, etc.
    question: str
    points: int = Field(default=2)
    answer: str = Field(default="")


class ExamQuestion(BaseModel):
    """A single exam question - designed for written exams, not MCQ."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    question_number: int = Field(default=1)
    question: str
    type: str = Field(default="written", description="written, calculation, essay, short_answer, definition")
    sub_questions: Optional[List[ExamSubQuestion]] = None  # For questions with parts a, b, c
    points: int = Field(default=1)
    topic: Optional[str] = None
    difficulty: str = Field(default="intermediate")
    answer: str = Field(default="")  # Full model answer
    marking_scheme: Optional[str] = None  # How points are distributed
    is_from_past_exam: bool = Field(default=False)  # Flag if this mimics a past exam question


class MockExam(BaseModel):
    """Complete mock exam structure - designed like a real written exam."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    course_id: str
    course_name: str
    title: str
    description: str
    instructions: str = Field(default="Answer all questions. Show all your work where applicable.")
    duration_minutes: int = Field(default=60)
    total_points: int
    passing_score: int
    questions: List[ExamQuestion]
    answers_revealed: bool = Field(default=False)  # Students reveal after completing
    based_on_past_exam: bool = Field(default=False)  # Was a past exam detected
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    difficulty: str = Field(default="intermediate")


class ExamSubmission(BaseModel):
    """Student's exam submission."""
    exam_id: str
    answers: Dict[str, str]  # question_id -> answer
    time_taken_seconds: int
    submitted_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class ExamResult(BaseModel):
    """Exam grading result."""
    exam_id: str
    score: int
    total_points: int
    percentage: float
    passed: bool
    time_taken_seconds: int
    question_results: List[Dict[str, Any]]
    feedback: str
    recommendations: List[str]
    graded_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class MockExamInput(BaseModel):
    """Input for mock exam generation."""
    course_id: str
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    difficulty: str = Field(default="intermediate")
    num_questions: int = Field(default=20, ge=5, le=50)
    duration_minutes: int = Field(default=60)
    question_types: Optional[List[str]] = None


class MockExamAgent(BaseAgent):
    """
    Mock Exam Agent for generating comprehensive assessments.
    
    Creates exams with:
    - Multiple choice questions
    - True/False questions
    - Short answer questions
    - Essay questions
    
    Features:
    - Automatic grading
    - Detailed feedback
    - Performance recommendations
    
    Example:
        >>> agent = MockExamAgent()
        >>> exam = agent.generate_exam(
        ...     course_id="course123",
        ...     course_name="Machine Learning",
        ...     num_questions=20
        ... )
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize Mock Exam Agent."""
        super().__init__(config)
        self.llm = LLMTool()
        self.rag_agent = RAGAgent()
        self.logger.info("MockExamAgent initialized")
    
    def execute(self, *args, **kwargs) -> AgentResponse:
        """Execute exam generation."""
        return self.generate_exam(**kwargs)
    
    def generate_exam(
        self,
        course_id: str,
        course_name: Optional[str] = None,
        material_ids: Optional[List[str]] = None,
        difficulty: str = "intermediate",
        num_questions: int = 20,
        duration_minutes: int = 60,
        question_types: Optional[List[str]] = None
    ) -> AgentResponse:
        """
        Generate a mock exam for a course.
        
        Args:
            course_id: Course identifier
            course_name: Optional course name for context
            material_ids: Optional list of specific material IDs to focus on
            difficulty: Target difficulty level
            num_questions: Number of questions
            duration_minutes: Time limit
            question_types: Types of questions to include
            
        Returns:
            AgentResponse with MockExam data
        """
        try:
            self.log_execution("Generating mock exam", {
                "course_id": course_id,
                "difficulty": difficulty,
                "num_questions": num_questions
            })
            
            # Get course content via RAG - specifically look for past exams
            rag_result = self.rag_agent.search(
                query=f"exam test examination questions problems exercises {course_name or ''}",
                course_id=course_id,
                top_k=15
            )
            
            context = rag_result.combined_text if rag_result.num_chunks > 0 else ""
            
            # Detect if there's a past exam in the materials
            past_exam_keywords = ["exam", "examination", "test", "final", "midterm", "quiz", "assessment"]
            has_past_exam = any(kw in context.lower() for kw in past_exam_keywords)
            
            # Generate questions using LLM - written exam style
            questions = self._generate_written_exam_questions(
                course_name=course_name or course_id,
                context=context,
                num_questions=num_questions,
                difficulty=difficulty,
                mimic_past_exam=has_past_exam
            )
            
            # Calculate total points
            total_points = sum(q.points for q in questions)
            passing_score = int(total_points * 0.5)  # 50% to pass
            
            # Create exam with instructions
            instructions = """
**Exam Instructions:**
1. Answer ALL questions in the space provided on your answer sheet.
2. Show all working where calculations are required.
3. Write clearly and legibly.
4. Read each question carefully before answering.
5. Allocate your time according to the marks for each question.
"""
            
            exam = MockExam(
                course_id=course_id,
                course_name=course_name or course_id,
                title=f"{course_name or 'Course'} - Mock Examination",
                description=f"A comprehensive {difficulty} level written examination covering key course concepts.",
                instructions=instructions.strip(),
                duration_minutes=duration_minutes,
                total_points=total_points,
                passing_score=passing_score,
                questions=questions,
                answers_revealed=False,
                based_on_past_exam=has_past_exam,
                difficulty=difficulty
            )
            
            return self._success_response(data=exam.model_dump())
            
        except Exception as e:
            return self.handle_exception(e)
    
    def _generate_written_exam_questions(
        self,
        course_name: str,
        context: str,
        num_questions: int,
        difficulty: str,
        mimic_past_exam: bool = False
    ) -> List[ExamQuestion]:
        """Generate written exam questions (not MCQ) using LLM."""
        
        system_prompt = """You are an expert university professor creating written examination papers.
Create rigorous, fair questions that test deep understanding.
Questions should be similar to real university/school exams - written answers, calculations, essays.
DO NOT create multiple choice questions. Create questions that require written responses."""

        past_exam_note = ""
        if mimic_past_exam:
            past_exam_note = """
IMPORTANT: I detected past exam content in the materials. Create questions that follow a similar style 
and difficulty level to the past exams. Replicate the question format and structure."""

        prompt = f"""Create a written examination paper with {num_questions} questions.

Course: {course_name}
Difficulty Level: {difficulty}
{past_exam_note}

{"Course Content and Materials:" + chr(10) + context if context else "Create general examination questions for this subject."}

Generate a JSON array of written exam questions. Each question should have:
- question_number: Sequential number (1, 2, 3...)
- question: The full question text (can be multi-part)
- type: One of "written", "calculation", "essay", "short_answer", "definition"
- sub_questions: For multi-part questions, array of {{"part": "a", "question": "...", "points": 2}}
- points: Total point value for this question (5-20 based on complexity)
- topic: What topic/chapter this tests
- difficulty: "beginner", "intermediate", or "advanced"
- answer: Complete model answer (full solution/response)
- marking_scheme: How points are distributed (e.g., "2 marks for definition, 3 marks for example")

Question Types to Include:
1. Definition questions: "Define X and give an example"
2. Short answer: "Explain briefly..."
3. Essay questions: "Discuss...", "Analyze...", "Compare and contrast..."
4. Calculation/Problem solving: If applicable to the subject
5. Application questions: "Given the following scenario..."

Rules:
1. Mix different question types
2. Start with easier questions, progress to harder ones
3. Include at least one essay-type question worth 15-20 points
4. Total points should be around {num_questions * 10}
5. Provide complete, detailed model answers
6. If mimicking a past exam, match the style closely

Return ONLY a valid JSON array, no other text."""

        response = self.llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        # Parse response
        questions = self._parse_written_questions(response.content, num_questions, mimic_past_exam)
        
        return questions
    
    def _parse_written_questions(
        self,
        text: str,
        expected_count: int,
        is_from_past_exam: bool = False
    ) -> List[ExamQuestion]:
        """Parse written exam questions from LLM response."""
        questions = []
        
        try:
            import re
            json_match = re.search(r'\[[\s\S]*\]', text)
            if json_match:
                json_str = json_match.group()
                
                # Log original JSON length
                logger.info(f"Found JSON array, length: {len(json_str)} chars")
                
                # Repair common JSON issues
                json_str = self._repair_json(json_str)
                
                logger.info(f"After repair, length: {len(json_str)} chars")
                
                try:
                    parsed = json.loads(json_str)
                    logger.info(f"Successfully parsed {len(parsed)} questions from JSON")
                except json.JSONDecodeError as parse_error:
                    # Log the error location for debugging
                    logger.error(f"JSON parse error: {parse_error}")
                    logger.error(f"Error at position {parse_error.pos}, showing context:")
                    start = max(0, parse_error.pos - 50)
                    end = min(len(json_str), parse_error.pos + 50)
                    logger.error(f"...{json_str[start:end]}...")
                    raise
                
                for i, item in enumerate(parsed):
                    # Parse sub_questions if present
                    sub_questions = None
                    if item.get("sub_questions"):
                        sub_questions = []
                        for sq in item["sub_questions"]:
                            sub_questions.append(ExamSubQuestion(
                                part=sq.get("part", chr(ord('a') + len(sub_questions))),
                                question=sq.get("question", ""),
                                points=sq.get("points", 2),
                                answer=sq.get("answer", "")
                            ))
                    
                    question = ExamQuestion(
                        question_number=item.get("question_number", i + 1),
                        question=item.get("question", "Question text"),
                        type=item.get("type", "written"),
                        sub_questions=sub_questions,
                        points=item.get("points", 10),
                        topic=item.get("topic"),
                        difficulty=item.get("difficulty", "intermediate"),
                        answer=item.get("answer", "Model answer not provided"),
                        marking_scheme=item.get("marking_scheme"),
                        is_from_past_exam=is_from_past_exam
                    )
                    questions.append(question)
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"Failed to parse JSON, creating default questions: {e}")
        
        # Create defaults if needed
        if len(questions) < expected_count:
            for i in range(len(questions), expected_count):
                questions.append(ExamQuestion(
                    question_number=i + 1,
                    question=f"Question {i + 1}: Explain the key concepts covered in this course section.",
                    type="written",
                    points=10,
                    answer="Model answer would be provided based on course content.",
                    is_from_past_exam=False
                ))
        
        return questions[:expected_count]
    
    def _repair_json(self, json_str: str) -> str:
        """Attempt to repair common JSON issues from LLM output."""
        import re
        
        # Remove any markdown code block markers
        json_str = re.sub(r'```json\s*', '', json_str)
        json_str = re.sub(r'```\s*$', '', json_str)
        json_str = re.sub(r'^```\s*', '', json_str)
        
        # Replace literal newlines and tabs with escaped versions for JSON
        # This must happen BEFORE control character removal
        json_str = json_str.replace('\r\n', '\\n')
        json_str = json_str.replace('\r', '\\n')
        json_str = json_str.replace('\n', '\\n')
        json_str = json_str.replace('\t', '\\t')
        
        # Remove other control characters (but not the escaped \n and \t we just created)
        # Only remove actual control bytes, not backslash-n sequences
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
            for pattern in ['},', '}]', '"}', '"]']: 
                pos = json_str.rfind(pattern)
                if pos > last_complete:
                    last_complete = pos
            
            if last_complete > 0:
                # Include the matched pattern
                end_pos = last_complete + 2
                json_str = json_str[:end_pos]
                logger.info(f"Truncated JSON at position {end_pos}")
                
                # Recount after truncation
                open_brackets = json_str.count('[') - json_str.count(']')
                open_braces = json_str.count('{') - json_str.count('}')
                
                # Add closing brackets/braces as needed
                json_str += '}' * max(0, open_braces)
                json_str += ']' * max(0, open_brackets)
        
        # Final cleanup of trailing commas after all fixes
        json_str = re.sub(r',(\s*[\]\}])', r'\1', json_str)
        
        return json_str
    
    def grade_exam(
        self,
        exam: MockExam,
        submission: ExamSubmission
    ) -> AgentResponse:
        """
        Grade a written exam submission using LLM evaluation.
        
        For written exams, the student answers on their own paper/sheet
        and then compares with the model answers. This method provides
        LLM-based evaluation of submitted answers for self-assessment.
        
        Args:
            exam: The mock exam
            submission: Student's answers
            
        Returns:
            AgentResponse with ExamResult data
        """
        try:
            question_results = []
            total_score = 0
            
            # Grade each question using LLM for written answers
            for question in exam.questions:
                student_answer = submission.answers.get(question.id, "")
                
                # For written exams, use LLM to evaluate the answer
                evaluation = self._evaluate_written_answer(
                    question=question,
                    student_answer=student_answer
                )
                
                points_earned = evaluation.get("points_earned", 0)
                total_score += points_earned
                
                question_results.append({
                    "question_id": question.id,
                    "question_number": question.question_number,
                    "question": question.question,
                    "type": question.type,
                    "student_answer": student_answer,
                    "model_answer": question.answer,
                    "marking_scheme": question.marking_scheme,
                    "points_earned": points_earned,
                    "max_points": question.points,
                    "feedback": evaluation.get("feedback", ""),
                    "sub_question_results": evaluation.get("sub_question_results", [])
                })
            
            # Calculate results
            percentage = (total_score / exam.total_points) * 100 if exam.total_points > 0 else 0
            passed = total_score >= exam.passing_score
            
            # Generate feedback
            feedback = self._generate_feedback(
                exam=exam,
                question_results=question_results,
                percentage=percentage,
                passed=passed
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                question_results=question_results,
                percentage=percentage
            )
            
            result = ExamResult(
                exam_id=exam.id,
                score=total_score,
                total_points=exam.total_points,
                percentage=round(percentage, 1),
                passed=passed,
                time_taken_seconds=submission.time_taken_seconds,
                question_results=question_results,
                feedback=feedback,
                recommendations=recommendations
            )
            
            return self._success_response(data=result.model_dump())
            
        except Exception as e:
            return self.handle_exception(e)
    
    def _evaluate_written_answer(
        self,
        question: ExamQuestion,
        student_answer: str
    ) -> Dict:
        """
        Evaluate a written answer using LLM.
        
        For written exams, we use the LLM to compare the student's
        answer against the model answer and marking scheme.
        """
        if not student_answer or not student_answer.strip():
            return {
                "points_earned": 0,
                "feedback": "No answer provided.",
                "sub_question_results": []
            }
        
        # Build the evaluation prompt
        prompt = f"""You are grading a written exam answer. Evaluate the student's response.

QUESTION: {question.question}

MODEL ANSWER: {question.answer}

MARKING SCHEME: {question.marking_scheme or "No specific marking scheme provided."}

STUDENT'S ANSWER: {student_answer}

TOTAL POINTS AVAILABLE: {question.points}

"""
        
        # Include sub-questions if present
        if question.sub_questions:
            prompt += "\nSUB-QUESTIONS:\n"
            for sq in question.sub_questions:
                prompt += f"  {sq.part}) {sq.question} ({sq.points} points) - Answer: {sq.answer}\n"
        
        prompt += """
Grade the student's answer and respond in JSON format:
{
    "points_earned": <number between 0 and max points>,
    "feedback": "<specific feedback on what was correct/incorrect>",
    "sub_question_results": [
        {"part": "a", "points_earned": <number>, "feedback": "<feedback>"},
        ...
    ]
}

Be fair but rigorous. Award partial credit where appropriate.
"""
        
        try:
            response = self.llm.generate(prompt)
            
            # Parse the response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
                # Ensure points don't exceed max
                result["points_earned"] = min(
                    result.get("points_earned", 0),
                    question.points
                )
                return result
        except Exception as e:
            logger.warning(f"Failed to evaluate answer: {e}")
        
        # Default: award half points if answer is substantial
        half_points = question.points / 2 if len(student_answer) > 50 else 0
        return {
            "points_earned": half_points,
            "feedback": "Could not automatically evaluate. Please review against the marking scheme.",
            "sub_question_results": []
        }
    
    def _generate_feedback(
        self,
        exam: MockExam,
        question_results: List[Dict],
        percentage: float,
        passed: bool
    ) -> str:
        """Generate overall exam feedback."""
        correct_count = sum(1 for r in question_results if r["is_correct"])
        total_count = len(question_results)
        
        if percentage >= 90:
            grade = "Excellent!"
        elif percentage >= 80:
            grade = "Great job!"
        elif percentage >= 70:
            grade = "Good work!"
        elif percentage >= 60:
            grade = "You passed!"
        else:
            grade = "Keep practicing!"
        
        feedback = f"{grade} You scored {percentage:.1f}% ({correct_count}/{total_count} questions correct). "
        
        if passed:
            feedback += "You have demonstrated a solid understanding of the material."
        else:
            feedback += f"You need {exam.passing_score - sum(r['points_earned'] for r in question_results)} more points to pass. Review the topics you missed."
        
        return feedback
    
    def _generate_recommendations(
        self,
        question_results: List[Dict],
        percentage: float
    ) -> List[str]:
        """Generate study recommendations based on results."""
        recommendations = []
        
        # Find topics with wrong answers
        wrong_topics = {}
        for result in question_results:
            if not result["is_correct"]:
                topic = result.get("topic", "General")
                wrong_topics[topic] = wrong_topics.get(topic, 0) + 1
        
        # Sort by most missed
        sorted_topics = sorted(wrong_topics.items(), key=lambda x: x[1], reverse=True)
        
        if sorted_topics:
            for topic, count in sorted_topics[:3]:
                recommendations.append(f"Review '{topic}' - you missed {count} question(s) in this area.")
        
        if percentage < 60:
            recommendations.append("Consider reviewing the entire course material before retaking.")
        elif percentage < 80:
            recommendations.append("Focus on understanding concepts, not just memorizing facts.")
        else:
            recommendations.append("Great performance! Challenge yourself with advanced topics.")
        
        return recommendations


if __name__ == "__main__":
    print("MockExamAgent - Testing")
    print("=" * 70)
    
    try:
        agent = MockExamAgent()
        print("✓ MockExamAgent initialized")
        
        result = agent.generate_exam(
            course_id="test-course",
            course_name="Python Programming",
            difficulty="intermediate",
            num_questions=5,
            duration_minutes=30
        )
        
        if result.success:
            print(f"✓ Mock exam generated")
            exam_data = result.data
            print(f"  - Title: {exam_data['title']}")
            print(f"  - Duration: {exam_data['duration_minutes']} mins")
            print(f"  - Total Points: {exam_data['total_points']}")
            print(f"  - Questions: {len(exam_data['questions'])}")
            for q in exam_data['questions'][:3]:
                print(f"    • [{q['type']}] {q['question'][:50]}...")
        else:
            print(f"✗ Failed: {result.error}")
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    print("\n" + "=" * 70)
