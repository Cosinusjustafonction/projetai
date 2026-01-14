from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from schools.routes import router as schools_router
from ai_routes import router as ai_router
import os

app = FastAPI(
    title="Study Buddy API",
    description="AI-powered educational platform with RAG, flashcards, quizzes, and more",
    version="1.0.0"
)

origins = [
    "http://localhost:3000",
    "http://localhost:3001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads directory for static file serving
uploads_dir = "uploads"
if not os.path.exists(uploads_dir):
    os.makedirs(uploads_dir)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

# Include routers
app.include_router(schools_router, tags=["Schools"], prefix="/api")
app.include_router(ai_router, prefix="/api")

@app.get("/", tags=["Root"])
async def read_root():
    return {
        "message": "Welcome to Study Buddy API",
        "version": "1.0.0",
        "features": [
            "Course Management",
            "AI-powered Deep Dive Explanations",
            "Flashcard Generation",
            "QCM Quiz Generation",
            "RAG-based Search",
            "Lab Assistance",
            "Notes Generation"
        ]
    }
