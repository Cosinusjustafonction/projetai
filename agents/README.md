# Agents - Phase 2

LangGraph agents that execute specific tasks within workflows.

## Files

### Course Mode Agents (Person 1)
- `base_agent.py` - Abstract base class
- `rag_agent.py` - Retrieves relevant chunks from Qdrant
- `graph_agent.py` - Queries Neo4j for prerequisites
- `course_agent.py` - Generates explanations using LLM
- `flashcard_agent.py` - Generates flashcards
- `xp_agent.py` - Awards XP
- `dashboard_agent.py` - Updates stats

### Interactive Agents (Person 2)
- `qcm_agent.py` - Generates and checks MCQs
- `practice_agent.py` - Generates and checks exercises
- `notes_agent.py` - Parses notes, extracts keywords

### Lab Agent (Person 3)
- `lab_agent.py` - Handles all lab operations

## Agent Pattern

All agents inherit from `BaseAgent` and implement `execute()`:

```python
class MyAgent(BaseAgent):
    def execute(self, state: dict) -> dict:
        # 1. Extract data from state
        # 2. Use tools to perform task
        # 3. Update state with results
        # 4. Return updated state
        return state
```

## State Management

Agents receive state, update it, and pass it to the next agent in the workflow.

State is a dictionary that flows through the workflow.
