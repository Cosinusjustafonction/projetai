"""
QCM Agent - Multiple Choice Quiz Generator and Checker

This agent generates multiple choice questions (MCQ/QCM) and validates answers.
Generates 10 questions by default with 4 choices each, includes explanations.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os
import json
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.llm_tool import LLMTool

logger = logging.getLogger(__name__)


class QCMQuestion(BaseModel):
    """Single QCM question model."""
    question: str
    choices: List[str]  # 4 choices
    correct_answer: int  # Index of correct choice (0-3)
    explanation: str  # Why this answer is correct


class QCMGenerateOutput(BaseModel):
    """Output for question generation."""
    topic: str
    questions: List[QCMQuestion]
    num_questions: int
    difficulty: str


class QCMCheckOutput(BaseModel):
    """Output for answer checking."""
    total_questions: int
    correct_answers: int
    score_percentage: float
    results: List[Dict[str, Any]]  # Per-question results


class QCMAgent:
    """
    QCM Agent for generating and checking multiple choice quizzes.

    Generates 10 questions by default, each with 4 choices.
    Provides explanations for correct answers.

    Example:
        >>> agent = QCMAgent()
        >>> result = agent.generate(
        ...     topic="Serverless Computing",
        ...     num_questions=10
        ... )
        >>> check_result = agent.check(
        ...     questions=result.questions,
        ...     user_answers=[0, 2, 1, 3, ...]
        ... )
    """

    def __init__(self, provider: str = "anthropic", model: Optional[str] = None):
        """
        Initialize QCM Agent.

        Args:
            provider: LLM provider (anthropic, openai, google)
            model: Optional specific model name
        """
        self.llm_tool = LLMTool(provider=provider, model=model)
        self.provider = provider
        logger.info(f"QCMAgent initialized with {provider}")

    def generate(
        self,
        topic: str,
        context: Optional[str] = None,
        num_questions: int = 10,
        difficulty: str = "intermediate"
    ) -> QCMGenerateOutput:
        """
        Generate multiple choice questions.

        Args:
            topic: Topic for the quiz
            context: Optional course context from RAG
            num_questions: Number of questions (default: 10)
            difficulty: Difficulty level (beginner/intermediate/advanced)

        Returns:
            QCMGenerateOutput with questions
        """
        try:
            logger.info(f"Generating {num_questions} QCM questions for: {topic}")

            # Build prompt for question generation
            prompt = self._build_generation_prompt(topic, context, num_questions, difficulty)

            system_prompt = """You are an expert educator creating multiple choice quizzes.
Generate questions in valid JSON format only.
Return ONLY a JSON array, no other text."""

            # Generate questions using LLM
            response = self.llm_tool.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7
            )

            # Parse LLM response into structured questions
            questions = self._parse_questions(response, num_questions, topic)

            logger.info(f"Generated {len(questions)} QCM questions")

            return QCMGenerateOutput(
                topic=topic,
                questions=questions,
                num_questions=len(questions),
                difficulty=difficulty
            )

        except Exception as e:
            logger.error(f"QCMAgent generation error: {str(e)}")
            return QCMGenerateOutput(
                topic=topic,
                questions=[],
                num_questions=0,
                difficulty=difficulty
            )

    def check(
        self,
        questions: List[QCMQuestion],
        user_answers: List[int]
    ) -> QCMCheckOutput:
        """
        Check user answers against correct answers.

        Args:
            questions: List of QCM questions
            user_answers: List of user's selected answer indices

        Returns:
            QCMCheckOutput with results
        """
        try:
            logger.info(f"Checking {len(questions)} QCM answers")

            if len(user_answers) != len(questions):
                logger.error(f"Mismatch: {len(user_answers)} answers for {len(questions)} questions")
                return QCMCheckOutput(
                    total_questions=len(questions),
                    correct_answers=0,
                    score_percentage=0.0,
                    results=[]
                )

            # Check each answer
            results = []
            correct_count = 0

            for i, (question, user_answer) in enumerate(zip(questions, user_answers)):
                is_correct = user_answer == question.correct_answer

                if is_correct:
                    correct_count += 1

                result = {
                    "question_number": i + 1,
                    "question": question.question,
                    "user_answer": user_answer,
                    "correct_answer": question.correct_answer,
                    "is_correct": is_correct,
                    "explanation": question.explanation,
                    "user_choice_text": question.choices[user_answer] if 0 <= user_answer < len(question.choices) else "Invalid",
                    "correct_choice_text": question.choices[question.correct_answer]
                }
                results.append(result)

            score_percentage = (correct_count / len(questions) * 100) if questions else 0

            logger.info(f"Quiz checked: {correct_count}/{len(questions)} correct ({score_percentage:.1f}%)")

            return QCMCheckOutput(
                total_questions=len(questions),
                correct_answers=correct_count,
                score_percentage=round(score_percentage, 1),
                results=results
            )

        except Exception as e:
            logger.error(f"QCMAgent checking error: {str(e)}")
            return QCMCheckOutput(
                total_questions=len(questions),
                correct_answers=0,
                score_percentage=0.0,
                results=[]
            )

    def _build_generation_prompt(
        self,
        topic: str,
        context: Optional[str],
        num_questions: int,
        difficulty: str
    ) -> str:
        """Build prompt for question generation."""

        prompt = f"""Generate {num_questions} multiple choice questions about "{topic}".

Difficulty: {difficulty}
{f'Use this context:\n{context}\n' if context else ''}

Return a JSON array with exactly {num_questions} questions in this format:
[
  {{
    "question": "Clear question text",
    "choices": ["Choice A", "Choice B", "Choice C", "Choice D"],
    "correct_answer": 0,
    "explanation": "Why this answer is correct"
  }}
]

Note: correct_answer is the index (0-3) of the correct choice.
Make questions challenging but fair for {difficulty} level.
Return ONLY the JSON array, no other text."""

        return prompt

    def _parse_questions(self, response: str, expected_count: int, topic: str) -> List[QCMQuestion]:
        """Parse LLM response into structured questions."""

        questions = []

        # Try to extract JSON from response
        try:
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                questions_data = json.loads(json_str)

                for q in questions_data:
                    choices = q.get('choices', [])
                    # Ensure exactly 4 choices
                    while len(choices) < 4:
                        choices.append(f"Option {len(choices) + 1}")
                    choices = choices[:4]

                    questions.append(QCMQuestion(
                        question=q.get('question', ''),
                        choices=choices,
                        correct_answer=min(max(q.get('correct_answer', 0), 0), 3),
                        explanation=q.get('explanation', '')
                    ))
        except json.JSONDecodeError:
            # Fallback parsing
            questions = self._parse_questions_fallback(response, topic)

        # Fill with placeholder questions if needed
        while len(questions) < expected_count:
            questions.append(QCMQuestion(
                question=f"What is an important concept about {topic}?",
                choices=["Option A", "Option B", "Option C", "Option D"],
                correct_answer=0,
                explanation="This is a placeholder question."
            ))

        return questions[:expected_count]

    def _parse_questions_fallback(self, response: str, topic: str) -> List[QCMQuestion]:
        """Fallback parsing for non-JSON responses."""
        questions = []
        lines = response.strip().split('\n')

        current_question = None
        current_choices = []
        current_correct = 0
        current_explanation = ""

        for line in lines:
            line = line.strip()

            if line.startswith(('Q', 'Question')) and ':' in line:
                if current_question and len(current_choices) >= 4:
                    questions.append(QCMQuestion(
                        question=current_question,
                        choices=current_choices[:4],
                        correct_answer=current_correct,
                        explanation=current_explanation
                    ))

                current_question = line.split(':', 1)[1].strip()
                current_choices = []
                current_correct = 0
                current_explanation = ""

            elif line.startswith(('A)', 'B)', 'C)', 'D)', 'A.', 'B.', 'C.', 'D.')):
                choice_text = line[2:].strip()
                current_choices.append(choice_text)

            elif line.lower().startswith('correct'):
                answer = line.split(':', 1)[1].strip().upper() if ':' in line else 'A'
                if answer and answer[0] in 'ABCD':
                    current_correct = ord(answer[0]) - ord('A')

            elif line.lower().startswith('explanation'):
                current_explanation = line.split(':', 1)[1].strip() if ':' in line else ''

        # Save last question
        if current_question and len(current_choices) >= 4:
            questions.append(QCMQuestion(
                question=current_question,
                choices=current_choices[:4],
                correct_answer=current_correct,
                explanation=current_explanation
            ))

        return questions


if __name__ == "__main__":
    print("QCMAgent - Testing")
    print("=" * 70)

    try:
        agent = QCMAgent()
        print("✓ QCMAgent initialized successfully")

        print("\n--- Test: Generate 5 questions ---")
        result = agent.generate(
            topic="Machine Learning",
            num_questions=5
        )

        print(f"✓ Generated {result.num_questions} questions")

        if result.questions:
            q = result.questions[0]
            print(f"\n  Question 1: {q.question}")
            for i, choice in enumerate(q.choices):
                marker = "✓" if i == q.correct_answer else " "
                print(f"    {chr(65+i)}) {choice} {marker}")

            # Test check
            print("\n--- Test: Check answers ---")
            check_result = agent.check(result.questions, [0, 1, 2, 3, 0])
            print(f"  Score: {check_result.correct_answers}/{check_result.total_questions}")
            print(f"  Percentage: {check_result.score_percentage}%")

    except Exception as e:
        print(f"✗ Test failed: {str(e)}")

    print("\n" + "=" * 70)
