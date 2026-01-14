"""
AI Routes - API endpoints for AI-powered features

Provides endpoints for:
- RAG search
- Deep dive explanations
- Flashcard generation
- QCM quiz generation
- Lab assistance
- Course summaries
- Notes generation
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import tools and agents
from tools.llm_tool import LLMTool, CodeLLMTool
from tools.vector_store import VectorStore
from tools.pdf_ingestion import PDFIngestionTool, ingest_uploaded_pdf

router = APIRouter(prefix="/ai", tags=["AI"])


# ============================================
# Request/Response Models
# ============================================

class RAGSearchRequest(BaseModel):
    """Request for RAG search."""
    query: str = Field(..., description="Search query")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class RAGSearchResponse(BaseModel):
    """Response from RAG search."""
    query: str
    results: List[Dict[str, Any]]
    num_results: int


class DeepDiveRequest(BaseModel):
    """Request for deep dive explanation."""
    topic: str = Field(..., description="Topic to explain")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = Field(default=None, description="Specific material IDs to use for RAG context")
    level: str = Field(default="intermediate", description="beginner/intermediate/advanced")
    use_rag: bool = Field(default=True, description="Use RAG context")


class DeepDiveResponse(BaseModel):
    """Response from deep dive."""
    topic: str
    explanation: str
    key_points: List[str]
    sources: List[Dict[str, Any]]
    provider: str


class FlashcardRequest(BaseModel):
    """Request for flashcard generation."""
    topic: str = Field(..., description="Topic for flashcards")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = Field(default=None, description="Specific material IDs to use for RAG context")
    num_cards: int = Field(default=10, ge=5, le=30)
    use_rag: bool = Field(default=True)


class Flashcard(BaseModel):
    """Single flashcard."""
    front: str
    back: str
    hint: Optional[str] = None


class FlashcardResponse(BaseModel):
    """Response from flashcard generation."""
    topic: str
    flashcards: List[Flashcard]
    provider: str


class QCMRequest(BaseModel):
    """Request for QCM generation."""
    topic: str = Field(..., description="Topic for quiz")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = Field(default=None, description="Specific material IDs to use for RAG context")
    num_questions: int = Field(default=10, ge=5, le=20)
    difficulty: str = Field(default="intermediate")
    use_rag: bool = Field(default=True)


class QCMQuestion(BaseModel):
    """Single QCM question."""
    question: str
    choices: List[str]
    correct_answer: int
    explanation: str


class QCMResponse(BaseModel):
    """Response from QCM generation."""
    topic: str
    questions: List[QCMQuestion]
    provider: str


class QCMCheckRequest(BaseModel):
    """Request to check QCM answers."""
    questions: List[QCMQuestion]
    user_answers: List[int]


class QCMCheckResponse(BaseModel):
    """Response from QCM check."""
    total_questions: int
    correct_count: int
    score_percentage: float
    results: List[Dict[str, Any]]
    xp_earned: int


class SummaryRequest(BaseModel):
    """Request for course summary."""
    topic: str
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = Field(default=None, description="Specific material IDs to use for RAG context")
    max_length: str = Field(default="medium", description="short/medium/long")
    use_rag: bool = Field(default=True)


class SummaryResponse(BaseModel):
    """Response from summary generation."""
    topic: str
    summary: str
    key_points: List[str]
    provider: str


class NotesRequest(BaseModel):
    """Request for notes generation."""
    topic: str
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = Field(default=None, description="Specific material IDs to use for RAG context")
    style: str = Field(default="structured", description="structured/bullet/cornell")
    use_rag: bool = Field(default=True)


class NotesResponse(BaseModel):
    """Response from notes generation."""
    topic: str
    notes: str
    format: str
    provider: str


class LabHelpRequest(BaseModel):
    """Request for lab assistance."""
    lab_name: str
    operation: str = Field(..., description="guide/debug/explain/similar")
    code: Optional[str] = None
    error: Optional[str] = None
    concept: Optional[str] = None


class LabHelpResponse(BaseModel):
    """Response from lab help."""
    lab_name: str
    operation: str
    response: str
    steps: Optional[List[str]] = None
    provider: str


class ChatRequest(BaseModel):
    """General chat request."""
    message: str
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = Field(default=None, description="Specific material IDs to use for RAG context")
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)
    use_rag: bool = Field(default=True)


class ChatResponse(BaseModel):
    """Chat response."""
    message: str
    sources: List[Dict[str, Any]]
    provider: str


# ============================================
# Helper Functions
# ============================================

def get_llm() -> LLMTool:
    """Get LLM tool instance."""
    return LLMTool()


def get_vector_store() -> VectorStore:
    """Get vector store instance."""
    return VectorStore()


def get_rag_context(
    query: str,
    course_id: Optional[str] = None,
    course_name: Optional[str] = None,
    material_ids: Optional[List[str]] = None,
    top_k: int = 5
) -> tuple[str, List[Dict[str, Any]]]:
    """Get RAG context for a query, optionally filtered by specific materials."""
    logger.info(f"=== RAG CONTEXT LOOKUP ===")
    logger.info(f"Query: {query}")
    logger.info(f"Course ID: {course_id}")
    logger.info(f"Course Name: {course_name}")
    logger.info(f"Material IDs: {material_ids}")
    
    store = VectorStore()
    
    # Build filter
    filter_metadata = {}
    if course_id:
        filter_metadata["course_id"] = course_id
    if course_name:
        filter_metadata["course_name"] = course_name
    
    logger.info(f"Filter metadata: {filter_metadata}")
    
    # Get more results if we need to filter by materials
    # Use a lower score threshold since OpenAI embeddings often have lower similarity scores
    results = store.search(
        query=query,
        top_k=top_k * 3 if material_ids else top_k,
        filter_metadata=filter_metadata if filter_metadata else None,
        score_threshold=0.1  # Lowered from 0.3 - OpenAI embeddings have lower similarity scores
    )
    
    logger.info(f"Search returned {len(results) if results else 0} results")
    if results:
        for i, r in enumerate(results[:2]):  # Log first 2 results
            logger.info(f"Result {i}: score={r.score}, metadata={r.metadata}, text_preview={r.text[:100]}...")
    
    # Filter by material_ids if provided
    if material_ids and results:
        filtered_results = [
            r for r in results 
            if r.metadata.get("material_id") in material_ids
        ]
        # Use filtered results if we got any, otherwise fall back to unfiltered
        if filtered_results:
            results = filtered_results[:top_k]
        else:
            results = results[:top_k]
    
    # Combine texts - use more context from the PDFs
    context = "\n\n---\n\n".join([r.text for r in results])
    sources = [{"text": r.text[:300] + "...", "score": r.score, "metadata": r.metadata} for r in results]
    
    logger.info(f"Final context length: {len(context)} chars")
    
    return context, sources


def parse_flashcards_from_response(text: str) -> List[Flashcard]:
    """Parse flashcards from LLM response."""
    flashcards = []
    
    # Try to parse structured format
    lines = text.strip().split('\n')
    current_front = None
    current_back = None
    current_hint = None
    
    for line in lines:
        line = line.strip()
        if line.lower().startswith(('q:', 'question:', 'front:')):
            if current_front and current_back:
                flashcards.append(Flashcard(front=current_front, back=current_back, hint=current_hint))
            current_front = line.split(':', 1)[1].strip()
            current_back = None
            current_hint = None
        elif line.lower().startswith(('a:', 'answer:', 'back:')):
            current_back = line.split(':', 1)[1].strip()
        elif line.lower().startswith(('hint:', 'h:')):
            current_hint = line.split(':', 1)[1].strip()
    
    # Don't forget the last card
    if current_front and current_back:
        flashcards.append(Flashcard(front=current_front, back=current_back, hint=current_hint))
    
    return flashcards


def parse_qcm_from_response(text: str) -> List[QCMQuestion]:
    """Parse QCM questions from LLM response."""
    questions = []
    
    import re
    
    # Split by question markers
    question_blocks = re.split(r'\n(?=\d+[\.\)]|\*\*Question)', text)
    
    for block in question_blocks:
        if not block.strip():
            continue
        
        lines = block.strip().split('\n')
        question_text = ""
        choices = []
        correct_idx = 0
        explanation = ""
        
        for line in lines:
            line = line.strip()
            # Question line
            if re.match(r'^\d+[\.\)]', line) or line.startswith('**Question'):
                question_text = re.sub(r'^[\d\.\)\*]+\s*Question:?\s*', '', line).strip()
            # Choice lines
            elif re.match(r'^[A-Da-d][\.\)]', line):
                choice = re.sub(r'^[A-Da-d][\.\)]\s*', '', line).strip()
                if '✓' in line or '(correct)' in line.lower() or '*' in line:
                    correct_idx = len(choices)
                    choice = choice.replace('✓', '').replace('(correct)', '').replace('*', '').strip()
                choices.append(choice)
            # Correct answer indicator
            elif line.lower().startswith(('correct:', 'answer:')):
                answer = line.split(':', 1)[1].strip().upper()
                if answer in 'ABCD':
                    correct_idx = ord(answer) - ord('A')
            # Explanation
            elif line.lower().startswith('explanation:'):
                explanation = line.split(':', 1)[1].strip()
        
        if question_text and len(choices) >= 2:
            questions.append(QCMQuestion(
                question=question_text,
                choices=choices[:4],  # Max 4 choices
                correct_answer=min(correct_idx, len(choices) - 1),
                explanation=explanation or "No explanation provided."
            ))
    
    return questions


# ============================================
# API Endpoints
# ============================================

@router.get("/status")
async def ai_status():
    """Check AI service status and available providers."""
    llm = LLMTool()
    available = llm.get_available_providers()
    
    return {
        "status": "online" if available else "no_providers",
        "available_providers": available,
        "vector_store": "online"
    }


@router.post("/rag/search", response_model=RAGSearchResponse)
async def rag_search(request: RAGSearchRequest):
    """Search course materials using RAG."""
    try:
        context, sources = get_rag_context(
            query=request.query,
            course_id=request.course_id,
            course_name=request.course_name,
            top_k=request.top_k
        )
        
        return RAGSearchResponse(
            query=request.query,
            results=sources,
            num_results=len(sources)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/deep-dive", response_model=DeepDiveResponse)
async def deep_dive(request: DeepDiveRequest):
    """Generate a deep dive explanation of a topic."""
    try:
        logger.info(f"=== DEEP DIVE REQUEST ===")
        logger.info(f"Topic: {request.topic}")
        logger.info(f"Course ID: {request.course_id}")
        logger.info(f"Use RAG: {request.use_rag}")
        logger.info(f"Material IDs: {request.material_ids}")
        
        llm = LLMTool()
        
        # Get RAG context if enabled
        context = ""
        sources = []
        if request.use_rag:
            context, sources = get_rag_context(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=8  # Get more context for deep dives
            )
            logger.info(f"RAG context retrieved: {len(context)} chars, {len(sources)} sources")
        else:
            logger.info("RAG is disabled for this request")
        
        # Build prompt
        system_prompt = f"""You are an expert educational tutor. Explain concepts clearly and thoroughly.
Adapt your explanation to a {request.level} level student.
Use examples, analogies, and clear structure.
IMPORTANT: Base your explanation primarily on the provided course material.
Always include key takeaways at the end."""
        
        prompt = f"""Please provide a comprehensive deep-dive explanation of: {request.topic}

{"COURSE MATERIAL TO USE:" + chr(10) + "=" * 50 + chr(10) + context + chr(10) + "=" * 50 if context else "No course material available - provide general information."}

Structure your response with:
1. Introduction
2. Core concepts (from the course material)
3. Detailed explanation
4. Examples
5. Key takeaways (as a bullet list)"""
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        # Extract key points
        key_points = []
        if "key takeaway" in response.content.lower():
            parts = response.content.lower().split("key takeaway")
            if len(parts) > 1:
                takeaway_section = parts[1]
                for line in takeaway_section.split('\n'):
                    if line.strip().startswith(('-', '•', '*', '1', '2', '3', '4', '5')):
                        key_points.append(line.strip().lstrip('-•*0123456789. '))
        
        return DeepDiveResponse(
            topic=request.topic,
            explanation=response.content,
            key_points=key_points[:5],
            sources=sources,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/flashcards", response_model=FlashcardResponse)
async def generate_flashcards(request: FlashcardRequest):
    """Generate flashcards for a topic."""
    try:
        llm = LLMTool()
        
        # Get RAG context if enabled
        context = ""
        if request.use_rag:
            context, _ = get_rag_context(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=6
            )
        
        system_prompt = """You are an expert educational content creator specializing in flashcards.
Create effective flashcards with clear, concise questions and answers.
IMPORTANT: Base all flashcards on the provided course material content.
Include helpful hints when appropriate."""
        
        prompt = f"""Create exactly {request.num_cards} flashcards about: {request.topic}

{"COURSE MATERIAL TO USE:" + chr(10) + "=" * 50 + chr(10) + context + chr(10) + "=" * 50 if context else "No course material available."}

Format each flashcard EXACTLY like this:
Q: [question or term from the material]
A: [answer or definition from the material]
Hint: [optional helpful hint]

Make the flashcards cover key concepts from the provided material."""
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        flashcards = parse_flashcards_from_response(response.content)
        
        # If parsing failed, create simple flashcards
        if not flashcards:
            flashcards = [
                Flashcard(
                    front=f"What is {request.topic}?",
                    back="Please regenerate for better results.",
                    hint="Try again"
                )
            ]
        
        return FlashcardResponse(
            topic=request.topic,
            flashcards=flashcards,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/qcm/generate", response_model=QCMResponse)
async def generate_qcm(request: QCMRequest):
    """Generate QCM quiz questions."""
    try:
        llm = LLMTool()
        
        # Get RAG context if enabled
        context = ""
        if request.use_rag:
            context, _ = get_rag_context(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=8
            )
        
        system_prompt = """You are an expert quiz creator. 
Create challenging but fair multiple choice questions.
IMPORTANT: Base all questions on the provided course material.
Always provide exactly 4 choices (A, B, C, D).
Mark the correct answer and provide an explanation."""
        
        prompt = f"""Create exactly {request.num_questions} multiple choice questions about: {request.topic}
Difficulty level: {request.difficulty}

{"COURSE MATERIAL TO USE:" + chr(10) + "=" * 50 + chr(10) + context + chr(10) + "=" * 50 if context else "No course material available."}

Format each question EXACTLY like this:
1. [Question text based on the material]
A) [Choice A]
B) [Choice B]
C) [Choice C]
D) [Choice D]
Correct: [A/B/C/D]
Explanation: [Why this answer is correct, referencing the material]

Make questions test understanding of the provided course material."""
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        questions = parse_qcm_from_response(response.content)
        
        return QCMResponse(
            topic=request.topic,
            questions=questions,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/qcm/check", response_model=QCMCheckResponse)
async def check_qcm(request: QCMCheckRequest):
    """Check QCM answers and calculate score."""
    try:
        results = []
        correct_count = 0
        
        for i, (question, user_answer) in enumerate(zip(request.questions, request.user_answers)):
            is_correct = user_answer == question.correct_answer
            if is_correct:
                correct_count += 1
            
            results.append({
                "question_index": i,
                "question": question.question,
                "user_answer": user_answer,
                "correct_answer": question.correct_answer,
                "is_correct": is_correct,
                "explanation": question.explanation
            })
        
        total = len(request.questions)
        score = (correct_count / total * 100) if total > 0 else 0
        
        # XP calculation: 10 XP per correct answer + bonus for high scores
        xp = correct_count * 10
        if score >= 90:
            xp += 50  # Bonus for excellence
        elif score >= 70:
            xp += 20  # Bonus for good performance
        
        return QCMCheckResponse(
            total_questions=total,
            correct_count=correct_count,
            score_percentage=score,
            results=results,
            xp_earned=xp
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summary", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """Generate a course/topic summary."""
    try:
        llm = LLMTool()
        
        # Get RAG context if enabled
        context = ""
        if request.use_rag:
            context, _ = get_rag_context(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=10  # More context for summaries
            )
        
        length_instruction = {
            "short": "Keep the summary to 2-3 paragraphs.",
            "medium": "Provide a comprehensive summary of 4-6 paragraphs.",
            "long": "Create a detailed summary covering all major aspects."
        }.get(request.max_length, "Provide a medium-length summary.")
        
        system_prompt = f"""You are an expert at creating clear, informative summaries.
{length_instruction}
IMPORTANT: Base your summary primarily on the provided course material.
Focus on the most important concepts and their relationships."""
        
        prompt = f"""Create a summary of: {request.topic}

{"COURSE MATERIAL TO SUMMARIZE:" + chr(10) + "=" * 50 + chr(10) + context + chr(10) + "=" * 50 if context else "No course material available."}

Include:
1. Main overview
2. Key concepts
3. Important details
4. Conclusion

End with a bullet list of 3-5 key takeaways."""
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        # Extract key points
        key_points = []
        lines = response.content.split('\n')
        for line in lines:
            if line.strip().startswith(('-', '•', '*')) and len(line.strip()) > 5:
                key_points.append(line.strip().lstrip('-•* '))
        
        return SummaryResponse(
            topic=request.topic,
            summary=response.content,
            key_points=key_points[-5:],  # Last 5 bullet points
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/notes", response_model=NotesResponse)
async def generate_notes(request: NotesRequest):
    """Generate study notes for a topic."""
    try:
        llm = LLMTool()
        
        # Get RAG context if enabled
        context = ""
        if request.use_rag:
            context, _ = get_rag_context(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=10
            )
        
        style_instruction = {
            "structured": "Use headers, subheaders, and organized sections.",
            "bullet": "Use concise bullet points throughout.",
            "cornell": "Use Cornell note-taking format with main notes, cues, and summary."
        }.get(request.style, "Use a clear, structured format.")
        
        system_prompt = f"""You are an expert note-taker.
{style_instruction}
IMPORTANT: Base all notes on the provided course material.
Create notes that are perfect for studying and review."""
        
        prompt = f"""Create comprehensive study notes for: {request.topic}

{"COURSE MATERIAL:" + chr(10) + "=" * 50 + chr(10) + context + chr(10) + "=" * 50 if context else "No course material available."}

The notes should:
1. Cover all major concepts from the material
2. Include definitions and examples from the material
3. Highlight important relationships
4. Be easy to review and memorize"""
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        return NotesResponse(
            topic=request.topic,
            notes=response.content,
            format=request.style,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/lab/help", response_model=LabHelpResponse)
async def lab_help(request: LabHelpRequest):
    """Get help with programming labs."""
    try:
        llm = CodeLLMTool()
        
        system_prompt = """You are an expert programming tutor.
Provide clear, step-by-step guidance.
When debugging, explain the issue and the fix.
Always use best practices and include code examples."""
        
        if request.operation == "guide":
            prompt = f"""Provide a step-by-step guide for the lab: {request.lab_name}
            
Include:
1. Prerequisites and setup
2. Step-by-step instructions
3. Code examples
4. Common pitfalls to avoid
5. Success criteria"""
        
        elif request.operation == "debug":
            prompt = f"""Debug this code from {request.lab_name}:

Code:
```
{request.code}
```

Error:
{request.error}

Please:
1. Identify the issue
2. Explain why it occurs
3. Provide the corrected code
4. Explain the fix"""
        
        elif request.operation == "explain":
            prompt = f"""Explain this programming concept for {request.lab_name}:

Concept: {request.concept}

Provide:
1. Clear definition
2. How it works
3. Code example
4. Common use cases"""
        
        elif request.operation == "similar":
            prompt = f"""Create a similar practice exercise based on: {request.lab_name}

The exercise should:
1. Test the same concepts
2. Be slightly different
3. Include requirements
4. Include starter code
5. Include expected output"""
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown operation: {request.operation}")
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt, temperature=0.3)
        
        # Extract steps if present
        steps = []
        lines = response.content.split('\n')
        for line in lines:
            if line.strip().startswith(('Step ', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
                steps.append(line.strip())
        
        return LabHelpResponse(
            lab_name=request.lab_name,
            operation=request.operation,
            response=response.content,
            steps=steps if steps else None,
            provider=response.provider
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """General chat with AI tutor."""
    try:
        llm = LLMTool()
        
        # Get RAG context if enabled
        context = ""
        sources = []
        if request.use_rag:
            context, sources = get_rag_context(
                query=request.message,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=5
            )
        
        system_prompt = """You are a helpful, friendly educational AI tutor.
Answer questions clearly and accurately.
IMPORTANT: Base your answers primarily on the provided course material when available.
Be encouraging and supportive."""
        
        # Build conversation context
        conversation = ""
        for msg in request.conversation_history[-5:]:  # Last 5 messages
            role = msg.get("role", "user")
            content = msg.get("content", "")
            conversation += f"{role.title()}: {content}\n"
        
        prompt = f"""{f"Course material context:{chr(10)}{context}{chr(10)}{chr(10)}" if context else ""}
{f"Previous conversation:{chr(10)}{conversation}{chr(10)}" if conversation else ""}
Student question: {request.message}

Please provide a helpful response."""
        
        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        return ChatResponse(
            message=response.content,
            sources=sources,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/pdf")
async def ingest_pdf(
    file_path: str,
    course_id: str,
    course_name: str,
    material_id: str,
    background_tasks: BackgroundTasks
):
    """Ingest a PDF into the vector store for RAG."""
    try:
        # Verify file exists
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        tool = PDFIngestionTool()
        result = tool.ingest_pdf(
            file_path=file_path,
            course_id=course_id,
            course_name=course_name,
            material_id=material_id
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        return {
            "success": True,
            "file_name": result.file_name,
            "pages": result.total_pages,
            "chunks": result.total_chunks
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# Learning Path Models
# ============================================

class LearningPathNodeModel(BaseModel):
    """A single node in the learning path."""
    id: str
    title: str
    description: str
    type: str  # lesson, quiz, practice, milestone
    status: str = "locked"  # locked, available, completed
    xp_reward: int = 10
    position: Dict[str, int] = Field(default_factory=lambda: {"x": 0, "y": 0})
    dependencies: List[str] = Field(default_factory=list)
    content_topic: Optional[str] = None
    difficulty: str = "intermediate"


class LearningPathModel(BaseModel):
    """Complete learning path structure."""
    id: str
    course_id: str
    course_name: str
    nodes: List[LearningPathNodeModel]
    current_node_id: str
    total_xp: int
    earned_xp: int = 0
    progress_percentage: float = 0.0


class LearningPathRequest(BaseModel):
    """Request for learning path generation."""
    course_id: str
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    difficulty: str = Field(default="intermediate")
    num_nodes: int = Field(default=10, ge=5, le=30)


class LearningPathCompleteNodeRequest(BaseModel):
    """Request to complete a learning path node."""
    path_id: str
    node_id: str
    score: Optional[float] = None


# ============================================
# Lab Models
# ============================================

class LabStepModel(BaseModel):
    """A single step in a lab exercise."""
    id: str
    order: int
    title: str
    description: str
    instructions: str
    starter_code: Optional[str] = None
    expected_output: Optional[str] = None
    solution_code: Optional[str] = None
    hints: List[str] = Field(default_factory=list)


class LabModel(BaseModel):
    """Complete lab exercise structure."""
    id: str
    course_id: str
    course_name: str
    title: str
    description: str
    difficulty: str = "intermediate"
    language: str = "python"
    estimated_time_minutes: int = 30
    steps: List[LabStepModel]
    learning_objectives: List[str] = Field(default_factory=list)
    prerequisites: List[str] = Field(default_factory=list)
    mode: str = "create"  # "solve" or "create"
    is_from_uploaded_lab: bool = False
    original_material_id: Optional[str] = None
    created_at: Optional[str] = None


class LabGenerateRequest(BaseModel):
    """Request for lab generation."""
    course_id: str
    course_name: Optional[str] = None
    topic: Optional[str] = None
    material_ids: Optional[List[str]] = None  # General course materials
    lab_material_ids: Optional[List[str]] = None  # Lab-specific materials (teacher uploaded)
    difficulty: str = Field(default="intermediate")
    language: str = Field(default="python")
    num_steps: int = Field(default=5, ge=3, le=10)
    mode: str = Field(default="create")  # "solve" or "create"


class LabSubmitRequest(BaseModel):
    """Request to submit lab code."""
    lab_id: str
    step_id: str
    code: str


class LabFeedbackModel(BaseModel):
    """Feedback on lab submission."""
    lab_id: str
    step_id: str
    is_correct: bool
    score: float
    feedback: str
    suggestions: List[str] = Field(default_factory=list)
    corrected_code: Optional[str] = None


class LabHintRequest(BaseModel):
    """Request for a lab hint."""
    lab_id: str
    step_id: str
    current_code: Optional[str] = None


# ============================================
# Mock Exam Models - Written Exam Format
# ============================================

class ExamSubQuestionModel(BaseModel):
    """Sub-question for multi-part questions."""
    part: str  # "a", "b", "c"
    question: str
    points: int


class ExamQuestionModel(BaseModel):
    """A single exam question - written format."""
    id: str
    question_number: int = 1
    question: str
    type: str = "written"  # written, calculation, essay, short_answer, definition
    sub_questions: Optional[List[ExamSubQuestionModel]] = None
    points: int = 10
    topic: Optional[str] = None
    difficulty: str = "intermediate"
    answer: str = ""  # Model answer
    marking_scheme: Optional[str] = None
    is_from_past_exam: bool = False


class MockExamModel(BaseModel):
    """Complete mock exam structure - written format."""
    id: str
    course_id: str
    course_name: str
    title: str
    description: str
    instructions: str = "Answer all questions."
    duration_minutes: int = 60
    total_points: int
    passing_score: int
    questions: List[ExamQuestionModel]
    answers_revealed: bool = False
    based_on_past_exam: bool = False
    created_at: Optional[str] = None
    difficulty: str = "intermediate"


class MockExamGenerateRequest(BaseModel):
    """Request for mock exam generation."""
    course_id: str
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    difficulty: str = Field(default="intermediate")
    num_questions: int = Field(default=20, ge=5, le=50)
    duration_minutes: int = Field(default=60)
    question_types: Optional[List[str]] = None


class MockExamSubmitRequest(BaseModel):
    """Request to submit mock exam answers."""
    exam_id: str
    answers: Dict[str, str]  # question_id -> answer
    time_taken_seconds: int


class MockExamResultModel(BaseModel):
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
    graded_at: Optional[str] = None


# ============================================
# Learning Path Endpoints
# ============================================

@router.post("/learning-path/generate", response_model=LearningPathModel)
async def generate_learning_path(request: LearningPathRequest):
    """Generate a Duolingo-style learning path for a course."""
    try:
        from agents.learning_path_agent import LearningPathAgent
        
        agent = LearningPathAgent()
        result = agent.generate_path(
            course_id=request.course_id,
            course_name=request.course_name,
            material_ids=request.material_ids,
            difficulty=request.difficulty,
            num_nodes=request.num_nodes
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        return LearningPathModel(**result.data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning-path/{course_id}", response_model=Optional[LearningPathModel])
async def get_learning_path(course_id: str):
    """Get the learning path for a course (from cache/storage)."""
    # In a real implementation, this would retrieve from database
    # For now, return None to indicate no saved path
    return None


@router.post("/learning-path/complete-node")
async def complete_learning_path_node(request: LearningPathCompleteNodeRequest):
    """Mark a learning path node as completed."""
    try:
        from agents.learning_path_agent import LearningPathAgent, LearningPath
        
        # In a real implementation, you would:
        # 1. Retrieve the learning path from database
        # 2. Update the node status
        # 3. Save back to database
        
        # For now, return a success response with XP earned
        return {
            "success": True,
            "xp_earned": 15,
            "next_node_id": None,
            "message": "Node completed successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# Lab Endpoints
# ============================================

@router.post("/labs/generate", response_model=LabModel)
async def generate_lab(request: LabGenerateRequest):
    """Generate a programming lab exercise."""
    try:
        from agents.lab_agent import LabAgent
        
        agent = LabAgent()
        result = agent.generate_lab(
            course_id=request.course_id,
            course_name=request.course_name,
            topic=request.topic,
            material_ids=request.material_ids,
            lab_material_ids=request.lab_material_ids,
            difficulty=request.difficulty,
            language=request.language,
            num_steps=request.num_steps,
            mode=request.mode
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        return LabModel(**result.data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/labs/{course_id}")
async def get_labs_by_course(course_id: str):
    """Get all labs for a course."""
    # In a real implementation, retrieve from database
    return {"labs": []}


@router.post("/labs/submit", response_model=LabFeedbackModel)
async def submit_lab_code(request: LabSubmitRequest):
    """Submit lab code for evaluation."""
    try:
        from agents.lab_agent import LabAgent, Lab, LabSubmission
        
        agent = LabAgent()
        
        # In a real implementation, you would retrieve the lab from database
        # For now, create a mock lab with the step
        mock_lab = Lab(
            id=request.lab_id,
            course_id="temp",
            course_name="temp",
            title="Lab",
            description="Lab description",
            steps=[
                {
                    "id": request.step_id,
                    "order": 1,
                    "title": "Step",
                    "description": "Step description",
                    "instructions": "Complete this step",
                    "hints": []
                }
            ]
        )
        
        submission = LabSubmission(
            lab_id=request.lab_id,
            step_id=request.step_id,
            code=request.code
        )
        
        result = agent.evaluate_submission(lab=mock_lab, submission=submission)
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        return LabFeedbackModel(**result.data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/labs/hint")
async def get_lab_hint(request: LabHintRequest):
    """Get a hint for a lab step."""
    try:
        from agents.lab_agent import LabAgent, Lab
        
        agent = LabAgent()
        
        # Mock lab for hint generation
        mock_lab = Lab(
            id=request.lab_id,
            course_id="temp",
            course_name="temp",
            title="Lab",
            description="Lab description",
            steps=[
                {
                    "id": request.step_id,
                    "order": 1,
                    "title": "Step",
                    "description": "Step description",
                    "instructions": "Complete this step",
                    "hints": ["Try breaking down the problem", "Check your syntax"]
                }
            ]
        )
        
        result = agent.get_hint(
            lab=mock_lab,
            step_id=request.step_id,
            current_code=request.current_code
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        return result.data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# Mock Exam Endpoints
# ============================================

@router.post("/mock-exams/generate", response_model=MockExamModel)
async def generate_mock_exam(request: MockExamGenerateRequest):
    """Generate a mock exam."""
    try:
        from agents.mock_exam_agent import MockExamAgent
        
        agent = MockExamAgent()
        result = agent.generate_exam(
            course_id=request.course_id,
            course_name=request.course_name,
            material_ids=request.material_ids,
            difficulty=request.difficulty,
            num_questions=request.num_questions,
            duration_minutes=request.duration_minutes,
            question_types=request.question_types
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        return MockExamModel(**result.data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mock-exams/{course_id}")
async def get_mock_exams_by_course(course_id: str):
    """Get all mock exams for a course."""
    # In a real implementation, retrieve from database
    return {"exams": []}


@router.post("/mock-exams/start")
async def start_mock_exam(exam_id: str):
    """Start a mock exam session."""
    # In a real implementation, this would create a timed session
    return {
        "session_id": exam_id,
        "started_at": __import__('datetime').datetime.now().isoformat(),
        "message": "Exam started"
    }


@router.post("/mock-exams/submit", response_model=MockExamResultModel)
async def submit_mock_exam(request: MockExamSubmitRequest):
    """Submit mock exam answers for grading."""
    try:
        from agents.mock_exam_agent import MockExamAgent, MockExam, ExamSubmission
        
        agent = MockExamAgent()
        
        # In a real implementation, retrieve exam from database
        # For now, create a basic grading response
        
        # Mock response since we don't have the actual exam
        return MockExamResultModel(
            exam_id=request.exam_id,
            score=0,
            total_points=0,
            percentage=0.0,
            passed=False,
            time_taken_seconds=request.time_taken_seconds,
            question_results=[],
            feedback="Please retrieve exam from database for actual grading.",
            recommendations=["Review the course material"],
            graded_at=__import__('datetime').datetime.now().isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# Updated Generation Endpoints with Material Selection
# ============================================

class FlashcardWithMaterialsRequest(BaseModel):
    """Request for flashcard generation with material selection."""
    topic: str = Field(..., description="Topic for flashcards")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    num_cards: int = Field(default=10, ge=5, le=30)
    use_rag: bool = Field(default=True)


class QCMWithMaterialsRequest(BaseModel):
    """Request for QCM generation with material selection."""
    topic: str = Field(..., description="Topic for quiz")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    num_questions: int = Field(default=10, ge=5, le=20)
    difficulty: str = Field(default="intermediate")
    use_rag: bool = Field(default=True)


class SummaryWithMaterialsRequest(BaseModel):
    """Request for summary generation with material selection."""
    topic: str
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    max_length: str = Field(default="medium")
    use_rag: bool = Field(default=True)


class DeepDiveWithMaterialsRequest(BaseModel):
    """Request for deep dive with material selection."""
    topic: str = Field(..., description="Topic to explain")
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_ids: Optional[List[str]] = None
    level: str = Field(default="intermediate")
    use_rag: bool = Field(default=True)


def get_rag_context_with_materials(
    query: str,
    course_id: Optional[str] = None,
    course_name: Optional[str] = None,
    material_ids: Optional[List[str]] = None,
    top_k: int = 5
) -> tuple[str, List[Dict[str, Any]]]:
    """Get RAG context for a query, optionally filtered by specific materials."""
    store = VectorStore()
    
    # Build filter
    filter_metadata = {}
    if course_id:
        filter_metadata["course_id"] = course_id
    if course_name:
        filter_metadata["course_name"] = course_name
    
    results = store.search(
        query=query,
        top_k=top_k * 2 if material_ids else top_k,  # Get more results if filtering by materials
        filter_metadata=filter_metadata if filter_metadata else None,
        score_threshold=0.1  # Lowered from 0.3 - OpenAI embeddings have lower similarity scores
    )
    
    # Filter by material_ids if provided
    if material_ids:
        filtered_results = [
            r for r in results 
            if r.metadata.get("material_id") in material_ids
        ]
        results = filtered_results[:top_k] if filtered_results else results[:top_k]
    
    # Combine texts
    context = "\n\n".join([r.text for r in results])
    sources = [{"text": r.text[:200] + "...", "score": r.score, "metadata": r.metadata} for r in results]
    
    return context, sources


@router.post("/flashcards/with-materials", response_model=FlashcardResponse)
async def generate_flashcards_with_materials(request: FlashcardWithMaterialsRequest):
    """Generate flashcards using specific course materials."""
    try:
        llm = get_llm()
        
        context = ""
        sources = []
        if request.use_rag:
            context, sources = get_rag_context_with_materials(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=5
            )
        
        system_prompt = """You are an expert educator creating study flashcards.
Create clear, concise flashcards that help students memorize and understand key concepts.
Use the provided course material as the source of information."""

        prompt = f"""Create {request.num_cards} flashcards about: {request.topic}

{f"Using this course material:{chr(10)}{context}" if context else "Create general flashcards about this topic."}

Format each flashcard as:
Q: [Question/Front of card]
A: [Answer/Back of card]
Hint: [Optional hint]

Make sure each flashcard:
- Tests a single concept
- Has a clear, specific question
- Has a concise but complete answer
- Optional hint that gives a clue without giving away the answer"""

        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        flashcards = parse_flashcards_from_response(response.content)
        
        # Ensure we have the requested number
        while len(flashcards) < request.num_cards:
            flashcards.append(Flashcard(
                front=f"Concept {len(flashcards) + 1} about {request.topic}?",
                back=f"Review the course material about {request.topic}.",
                hint="Check your notes"
            ))
        
        return FlashcardResponse(
            topic=request.topic,
            flashcards=flashcards[:request.num_cards],
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/qcm/with-materials", response_model=QCMResponse)
async def generate_qcm_with_materials(request: QCMWithMaterialsRequest):
    """Generate QCM quiz using specific course materials."""
    try:
        llm = get_llm()
        
        context = ""
        sources = []
        if request.use_rag:
            context, sources = get_rag_context_with_materials(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=5
            )
        
        system_prompt = """You are an expert educator creating multiple choice quizzes.
Create challenging but fair questions that test understanding.
Use the provided course material as the source of questions."""

        prompt = f"""Create {request.num_questions} multiple choice questions about: {request.topic}
Difficulty: {request.difficulty}

{f"Course material:{chr(10)}{context}" if context else "Create general questions about this topic."}

For each question provide:
1. The question text
2. Four answer choices (A, B, C, D)
3. The correct answer (as a number 0-3 for A-D)
4. An explanation of why the answer is correct

Format:
**Question 1:** [Question text]
A) [Choice A]
B) [Choice B]
C) [Choice C]
D) [Choice D]
Correct: [0-3]
Explanation: [Why this is correct]"""

        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        questions = parse_qcm_from_response(response.content)
        
        return QCMResponse(
            topic=request.topic,
            questions=questions[:request.num_questions],
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/deep-dive/with-materials", response_model=DeepDiveResponse)
async def deep_dive_with_materials(request: DeepDiveWithMaterialsRequest):
    """Generate deep dive explanation using specific course materials."""
    try:
        llm = get_llm()
        
        context = ""
        sources = []
        if request.use_rag:
            context, sources = get_rag_context_with_materials(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=5
            )
        
        system_prompt = f"""You are an expert educator providing in-depth explanations.
Adjust your explanation to {request.level} level.
Use the provided course material as the foundation."""

        prompt = f"""Provide a comprehensive deep dive explanation of: {request.topic}

{f"Course material context:{chr(10)}{context}" if context else ""}

Structure your explanation with:
1. Introduction - What this is and why it matters
2. Core Concepts - The fundamental ideas
3. How It Works - Detailed explanation
4. Examples - Practical applications
5. Key Takeaways - Main points to remember

Make it engaging and educational for a {request.level} level student."""

        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        # Extract key points from response
        lines = response.content.split('\n')
        key_points = [line.strip().lstrip('- •*0123456789.)')[:100] 
                      for line in lines 
                      if line.strip() and any(line.strip().startswith(c) for c in '-•*')][:5]
        
        if not key_points:
            key_points = ["Review the explanation above for key concepts"]
        
        return DeepDiveResponse(
            topic=request.topic,
            explanation=response.content,
            key_points=key_points,
            sources=sources,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summary/with-materials", response_model=SummaryResponse)
async def generate_summary_with_materials(request: SummaryWithMaterialsRequest):
    """Generate summary using specific course materials."""
    try:
        llm = get_llm()
        
        context = ""
        if request.use_rag:
            context, _ = get_rag_context_with_materials(
                query=request.topic,
                course_id=request.course_id,
                course_name=request.course_name,
                material_ids=request.material_ids,
                top_k=5
            )
        
        length_guide = {
            "short": "in 100-150 words",
            "medium": "in 250-350 words",
            "long": "in 500-700 words"
        }
        
        system_prompt = """You are an expert at creating clear, concise summaries.
Focus on the most important concepts and key takeaways.
Use the provided course material as the source."""

        prompt = f"""Create a {request.max_length} summary about: {request.topic}
{length_guide.get(request.max_length, "in 250-350 words")}

{f"Course material:{chr(10)}{context}" if context else "Create a general summary about this topic."}

Structure:
1. Brief overview
2. Main concepts
3. Key takeaways

End with 3-5 bullet points summarizing the key points."""

        response = llm.generate(prompt=prompt, system_prompt=system_prompt)
        
        # Extract key points
        lines = response.content.split('\n')
        key_points = [line.strip().lstrip('- •*0123456789.)') 
                      for line in lines 
                      if line.strip().startswith(('-', '•', '*'))][-5:]
        
        if not key_points:
            key_points = ["Review the summary for key points"]
        
        return SummaryResponse(
            topic=request.topic,
            summary=response.content,
            key_points=key_points,
            provider=response.provider
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
