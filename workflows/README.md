# Workflows - Phase 2

LangGraph workflows that orchestrate agents to complete user tasks.

## Overview

All 13 workflows have been implemented using LangGraph. Each workflow:
- Orchestrates multiple agents in sequence
- Maintains state through the execution pipeline
- Returns standardized `WorkflowResult` with success/data/error
- Includes comprehensive error handling
- Has test blocks for validation

## Structure

```
workflows/
├── base_workflow.py          # Foundation class for all workflows
├── course_mode/              # 7 Course Mode workflows
│   ├── deep_dive.py          # Detailed concept explanation
│   ├── summary.py            # Quick concept summary
│   ├── flashcards.py         # Generate 10 flashcards
│   ├── youtube.py            # Find 3 videos (1 long/1 medium/1 short)
│   ├── qcm.py                # Generate & check 10 MCQs
│   ├── practice.py           # Generate 3 practice exercises
│   └── notes.py              # Analyze uploaded notes
├── lab_mode/                 # 4 Lab Mode workflows
│   ├── step_by_step.py       # Guided lab walkthrough
│   ├── concept_explain.py    # Explain lab theory
│   ├── debug.py              # Debug user's code
│   └── similar_lab.py        # Generate similar practice lab
└── planner_mode/             # 2 Planner Mode workflows
    ├── planner.py            # Generate study schedule
    └── dashboard.py          # User statistics & progress
```

## Base Workflow

All workflows inherit from `BaseWorkflow` which provides:

```python
class BaseWorkflow:
    def __init__(self, name: str):
        self.name = name
        self.logger = get_logger(f"workflow.{name}")
        self.graph = None

    def build_graph(self) -> StateGraph:
        """Must be implemented by subclasses"""
        raise NotImplementedError()

    def execute(self, input_data: Dict[str, Any]) -> WorkflowResult:
        """Execute the workflow and return standardized result"""
        # Builds graph, initializes state, invokes workflow
        # Returns WorkflowResult(success, data, error, metadata)
```

**WorkflowState** (TypedDict):
- `user_id`: User identifier
- `input_data`: Input parameters
- Agent outputs: `rag_output`, `graph_output`, `course_output`, etc.
- `final_output`: Final result to return
- `error`: Error message if any

**WorkflowResult** (Pydantic):
- `success`: bool
- `data`: Final output data
- `error`: Error message
- `metadata`: Additional info (workflow name, user_id, etc.)

## Course Mode Workflows (7)

### 1. Deep Dive Workflow
**Flow**: RAG → Graph → Course → XP → Dashboard

Generates detailed concept explanations with prerequisites.

```python
workflow = DeepDiveWorkflow()
result = workflow.execute({
    "user_id": "alice",
    "topic": "Neural Networks",
    "course": "Machine Learning"
})
# Returns: explanation, key_points, prerequisites, 50 XP
```

### 2. Summary Workflow
**Flow**: RAG → Course → XP

Generates concise summaries (faster than deep dive).

```python
result = workflow.execute({
    "user_id": "alice",
    "topic": "Docker Containers"
})
# Returns: summary, key_points, 30 XP
```

### 3. Flashcards Workflow
**Flow**: RAG → Flashcard → XP

Generates 10 flashcards for spaced repetition.

```python
result = workflow.execute({
    "user_id": "alice",
    "topic": "Python Decorators",
    "num_cards": 10
})
# Returns: 10 flashcards (front/back/hint), 40 XP
```

### 4. YouTube Workflow
**Flow**: Graph → YouTube → XP

Finds 3 videos with optimal duration distribution.

```python
result = workflow.execute({
    "user_id": "alice",
    "topic": "Git Branching"
})
# Returns: 3 videos (1 long, 1 medium, 1 short), 20 XP
```

### 5. QCM Workflow
**Flow (Generate)**: RAG → QCM_Generate
**Flow (Check)**: QCM_Check → XP

Generates 10 MCQs and checks answers.

```python
# Generate questions
result = workflow.generate_questions({
    "topic": "SQL Joins",
    "num_questions": 10
})

# Check answers
result = workflow.check_answers({
    "user_id": "alice",
    "questions": questions,
    "user_answers": [0, 2, 1, 3, ...]
})
# Returns: score, feedback, XP based on performance
```

### 6. Practice Workflow
**Flow**: RAG → Practice → XP

Generates 3 practice exercises with hints.

```python
result = workflow.execute({
    "user_id": "alice",
    "topic": "Recursion",
    "num_exercises": 3,
    "is_code": True
})
# Returns: 3 exercises with hints, 35 XP
```

### 7. Notes Workflow
**Flow**: Notes → Flashcards → Graph → XP

Analyzes uploaded notes, extracts concepts, generates flashcards.

```python
result = workflow.execute({
    "user_id": "alice",
    "notes_text": "My lecture notes...",
    "generate_flashcards": True
})
# Returns: concepts, summary, flashcards, XP (25-100 based on concepts)
```

## Lab Mode Workflows (4)

### 8. Step-by-Step Workflow
**Flow**: Graph → Lab → XP

Provides guided lab walkthrough.

```python
result = workflow.execute({
    "user_id": "alice",
    "lab_name": "Azure Functions Lab"
})
# Returns: step-by-step instructions, 60 XP
```

### 9. Concept Explain Workflow
**Flow**: RAG → Graph → Course → XP

Explains theoretical concepts behind labs.

```python
result = workflow.execute({
    "user_id": "alice",
    "lab_name": "Docker Containers Lab",
    "concept": "containerization"
})
# Returns: explanation, key_points, 25 XP
```

### 10. Debug Workflow
**Flow**: Lab (Debug) → XP

Debugs user's code using qwen2.5-coder.

```python
result = workflow.execute({
    "user_id": "alice",
    "lab_name": "Python Functions Lab",
    "code": "def hello():\n  print('hello'",
    "error": "SyntaxError: unexpected EOF"
})
# Returns: analysis, fix suggestions, 15 XP
```

### 11. Similar Lab Workflow
**Flow**: Graph → Lab (Generate) → XP

Generates similar practice lab using qwen2.5-coder.

```python
result = workflow.execute({
    "user_id": "alice",
    "lab_name": "REST API Lab",
    "difficulty": "intermediate"
})
# Returns: new similar lab exercise, 45 XP
```

## Planner Mode Workflows (2)

### 12. Planner Workflow
**Flow**: Planner → XP

Generates personalized study schedule.

```python
result = workflow.execute({
    "user_id": "alice",
    "target_concepts": ["Docker", "Kubernetes"],
    "available_hours_per_day": 2
})
# Returns: study sessions with time slots, 30 XP
```

### 13. Dashboard Workflow
**Flow**: Dashboard → Graph (Mastery)

Aggregates user statistics and progress.

```python
result = workflow.execute({
    "user_id": "alice",
    "time_range": 7
})
# Returns: XP, level, streak, activities, mastery
```

## XP Distribution

| Activity | XP Awarded |
|----------|-----------|
| Deep Dive | 50 XP |
| Summary | 30 XP |
| Flashcards | 40 XP |
| YouTube | 20 XP |
| QCM | Variable (based on score) |
| Practice | 35 XP |
| Notes | 25-100 XP (based on concepts) |
| Lab Completion | 60 XP |
| Concept Explain | 25 XP |
| Debug Help | 15 XP |
| Similar Lab | 45 XP |
| Study Planning | 30 XP |

## Error Handling

All workflows handle errors gracefully:
- Critical errors: Stop workflow, return error in `WorkflowResult`
- Non-critical errors: Log warning, continue with fallback
- Agent failures: Captured and returned with context

```python
result = workflow.execute(input_data)
if result.success:
    print(f"Success: {result.data}")
else:
    print(f"Error: {result.error}")
```

## Testing

Each workflow includes a `__main__` block for testing:

```bash
# Test individual workflow
python backend/workflows/course_mode/deep_dive.py

# Test all workflows
python -m pytest backend/tests/test_workflows.py
```

## Integration with API

Workflows are called from FastAPI endpoints:

```python
from workflows.course_mode.deep_dive import DeepDiveWorkflow

@app.post("/api/course/deep-dive")
async def deep_dive(request: DeepDiveRequest):
    workflow = DeepDiveWorkflow()
    result = workflow.execute({
        "user_id": request.user_id,
        "topic": request.topic,
        "course": request.course
    })
    if result.success:
        return result.data
    else:
        raise HTTPException(status_code=500, detail=result.error)
```

## Next Steps

1. **API Integration**: Connect workflows to FastAPI endpoints
2. **Frontend Integration**: Build UI components for each workflow
3. **Testing**: Write comprehensive integration tests
4. **Monitoring**: Add workflow execution metrics
5. **Optimization**: Profile and optimize slow workflows

## Notes

- All workflows are **approach-agnostic** (work with any UI)
- Use **qwen2.5-coder** for code tasks (debug, lab)
- Use **llama3.2** for explanations and text generation
- LangGraph handles state management and execution flow
- Workflows can be composed/chained as needed
