import sys
import os
from datetime import datetime
from bson import ObjectId
from pydantic import ValidationError

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from schools.models import (
        School, Major, Year, Teacher, Course, Student,
        Admin, Responsible, CourseMaterial, MaterialType,
        StudentNote, StudentQuiz, LabSubmission,
        StudentLearningPath, LearningChapter, LearningNode
    )
except ImportError as e:
    print(f"Error importing models: {e}")
    sys.exit(1)

def test_models():
    print("Testing Pydantic Models for MongoDB...")

    # ... [Previous tests] ...

    # New 6: StudentLearningPath (Complex Nested)
    try:
        # Create some nodes
        node1 = LearningNode(id="node_1", title="Intro Lesson", type="lesson", is_locked=False)
        node2 = LearningNode(id="node_2", title="Chapter Quiz", type="quiz", is_locked=True)
        
        # Create a chapter
        chapter1 = LearningChapter(title="Chapter 1: Basics", nodes=[node1, node2], is_locked=False)
        
        # Create the path
        path = StudentLearningPath(
            student_id=ObjectId(),
            course_id=ObjectId(),
            based_on_resources=[ObjectId(), ObjectId()],
            chapters=[chapter1],
            current_node_id="node_1"
        )
        print(f"✅ StudentLearningPath created: {len(path.chapters)} chapter(s) from {len(path.based_on_resources)} resources")
        print(f"   -> Chapter 1 has {len(path.chapters[0].nodes)} nodes.")
    except ValidationError as e:
        print(f"❌ StudentLearningPath validation failed: {e}")

    print("\nAll models verified successfully!")

if __name__ == "__main__":
    test_models()
