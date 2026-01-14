"""
Study Buddy AI Agents

Multi-provider AI agents for educational content generation.
Supports Anthropic Claude, OpenAI GPT, and Google Gemini.
"""

from agents.rag_agent import RAGAgent, RAGOutput
from agents.course_agent import CourseAgent, CourseOutput
from agents.flashcard_agent import FlashcardAgent, FlashcardOutput, Flashcard
from agents.qcm_agent import QCMAgent, QCMGenerateOutput, QCMCheckOutput, QCMQuestion
from agents.learning_path_agent import LearningPathAgent, LearningPath, LearningPathNode
from agents.mock_exam_agent import MockExamAgent, MockExam, ExamQuestion, ExamResult
from agents.lab_agent import LabAgent, Lab, LabStep, LabFeedback

__all__ = [
    # RAG
    "RAGAgent",
    "RAGOutput",
    # Course
    "CourseAgent",
    "CourseOutput",
    # Flashcard
    "FlashcardAgent",
    "FlashcardOutput",
    "Flashcard",
    # QCM
    "QCMAgent",
    "QCMGenerateOutput",
    "QCMCheckOutput",
    "QCMQuestion",
    # Learning Path
    "LearningPathAgent",
    "LearningPath",
    "LearningPathNode",
    # Mock Exam
    "MockExamAgent",
    "MockExam",
    "ExamQuestion",
    "ExamResult",
    # Lab
    "LabAgent",
    "Lab",
    "LabStep",
    "LabFeedback",
]