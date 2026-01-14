const API_URL = "http://localhost:8000/api";

export async function apiRequest(endpoint: string, method: string = "GET", body?: any, token?: string) {
    const headers: Record<string, string> = {
        "Content-Type": "application/json",
    };

    // NOTE: In a real app, token would be handled more securely
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch(`${API_URL}${endpoint}`, {
        method,
        headers,
        body: body ? JSON.stringify(body) : undefined,
    });

    if (!res.ok) {
        // Try to parse error message
        try {
            const err = await res.json();
            throw new Error(err.detail || "API Error");
        } catch (e) {
            throw new Error(`API Error: ${res.statusText}`);
        }
    }

    return res.json();
}

// ===========================================
// TYPE DEFINITIONS
// ===========================================

export interface Flashcard {
    front: string;
    back: string;
    hint?: string;
}

export interface QCMQuestion {
    question: string;
    choices: string[];
    correct_answer: number;
    explanation: string;
}

export interface RAGResult {
    text: string;
    score: number;
    metadata: Record<string, any>;
}

export interface DeepDiveResponse {
    topic: string;
    explanation: string;
    key_points: string[];
    sources: RAGResult[];
    provider: string;
}

export interface FlashcardResponse {
    topic: string;
    flashcards: Flashcard[];
    provider: string;
}

export interface QCMResponse {
    topic: string;
    questions: QCMQuestion[];
    provider: string;
}

export interface QCMCheckResponse {
    total_questions: number;
    correct_count: number;
    score_percentage: number;
    results: any[];
    xp_earned: number;
}

export interface SummaryResponse {
    topic: string;
    summary: string;
    key_points: string[];
    provider: string;
}

export interface NotesResponse {
    topic: string;
    notes: string;
    format: string;
    provider: string;
}

export interface LabHelpResponse {
    lab_name: string;
    operation: string;
    response: string;
    steps?: string[];
    provider: string;
}

export interface ChatResponse {
    message: string;
    sources: RAGResult[];
    provider: string;
}

// Learning Path Types
export interface NodeContent {
    lesson_text?: string;
    quiz_questions?: Array<{
        question: string;
        options: string[];
        correct_answer: number;
        explanation?: string;
    }>;
    practice_exercises?: Array<{
        task: string;
        hints: string[];
        solution: string;
    }>;
    milestone_summary?: string;
}

export interface LearningPathNode {
    id: string;
    title: string;
    description: string;
    type: "lesson" | "quiz" | "practice" | "milestone";
    status: "locked" | "available" | "completed";
    xp_reward: number;
    position: { x: number; y: number };
    dependencies: string[];
    content_topic?: string;
    difficulty?: string;
    content?: NodeContent;
}

export interface LearningPath {
    id: string;
    course_id: string;
    course_name: string;
    nodes: LearningPathNode[];
    current_node_id: string;
    total_xp: number;
    earned_xp: number;
    progress_percentage: number;
}

// Lab Types
export interface LabStep {
    id: string;
    order: number;
    title: string;
    description: string;
    instructions: string;
    starter_code?: string;
    expected_output?: string;
    solution_code?: string;
    hints: string[];
}

export interface Lab {
    id: string;
    course_id: string;
    course_name: string;
    title: string;
    description: string;
    difficulty: "beginner" | "intermediate" | "advanced";
    language: string;
    estimated_time_minutes: number;
    steps: LabStep[];
    learning_objectives: string[];
    prerequisites: string[];
    mode: "solve" | "create";
    is_from_uploaded_lab?: boolean;
    original_material_id?: string;
    created_at?: string;
}

export interface LabSubmission {
    lab_id: string;
    step_id: string;
    code: string;
    submitted_at?: string;
}

export interface LabFeedback {
    lab_id: string;
    step_id: string;
    is_correct: boolean;
    score: number;
    feedback: string;
    suggestions: string[];
    corrected_code?: string;
}

// Mock Exam Types - Written exam format (not MCQ)
export interface ExamSubQuestion {
    part: string;  // "a", "b", "c"
    question: string;
    points: number;
}

export interface ExamQuestion {
    id: string;
    question_number: number;
    question: string;
    type: "written" | "calculation" | "essay" | "short_answer" | "definition";
    sub_questions?: ExamSubQuestion[];
    points: number;
    topic?: string;
    difficulty: string;
    answer: string;  // Model answer
    marking_scheme?: string;
    is_from_past_exam?: boolean;
}

export interface MockExam {
    id: string;
    course_id: string;
    course_name: string;
    title: string;
    description: string;
    instructions: string;
    duration_minutes: number;
    total_points: number;
    passing_score: number;
    questions: ExamQuestion[];
    answers_revealed: boolean;
    based_on_past_exam: boolean;
    created_at?: string;
    difficulty: "beginner" | "intermediate" | "advanced";
}

export interface MockExamSession {
    session_id: string;
    started_at: string;
    message: string;
}

export interface MockExamResult {
    exam_id: string;
    score: number;
    total_points: number;
    percentage: number;
    passed: boolean;
    time_taken_seconds: number;
    question_results: {
        question_id: string;
        question: string;
        type: string;
        student_answer: string;
        correct_answer: string;
        is_correct: boolean;
        points_earned: number;
        max_points: number;
        explanation?: string;
    }[];
    feedback: string;
    recommendations: string[];
    graded_at?: string;
}


export const API = {
    // Auth
    login: (email: string) => apiRequest("/login", "POST", { email }),
    
    // Schools
    getSchools: () => apiRequest("/schools"),
    getSchool: (id: string) => apiRequest(`/schools/${id}`),
    createSchool: (data: any) => apiRequest("/schools", "POST", data),
    updateSchool: (id: string, data: any) => apiRequest(`/schools/${id}`, "PUT", data),
    deleteSchool: (id: string) => apiRequest(`/schools/${id}`, "DELETE"),
    
    // Users
    getUsers: () => apiRequest("/users"),
    getUsersByRole: (role: string) => apiRequest(`/users/role/${role}`),
    getUser: (id: string) => apiRequest(`/users/${id}`),
    createUser: (data: any) => apiRequest("/users", "POST", data),
    updateUser: (id: string, data: any) => apiRequest(`/users/${id}`, "PUT", data),
    deleteUser: (id: string) => apiRequest(`/users/${id}`, "DELETE"),
    
    // Majors
    getMajors: () => apiRequest("/majors"),
    getMajor: (id: string) => apiRequest(`/majors/${id}`),
    createMajor: (data: any) => apiRequest("/majors", "POST", data),
    updateMajor: (id: string, data: any) => apiRequest(`/majors/${id}`, "PUT", data),
    deleteMajor: (id: string) => apiRequest(`/majors/${id}`, "DELETE"),

    // Years/Levels
    getYears: () => apiRequest("/years"),
    getYear: (id: string) => apiRequest(`/years/${id}`),
    createYear: (data: any) => apiRequest("/years", "POST", data),
    updateYear: (id: string, data: any) => apiRequest(`/years/${id}`, "PUT", data),
    deleteYear: (id: string) => apiRequest(`/years/${id}`, "DELETE"),

    // Courses
    getCourses: () => apiRequest("/courses"),
    getCourse: (id: string) => apiRequest(`/courses/${id}`),
    createCourse: (data: any) => apiRequest("/courses", "POST", data),
    updateCourse: (id: string, data: any) => apiRequest(`/courses/${id}`, "PUT", data),
    deleteCourse: (id: string) => apiRequest(`/courses/${id}`, "DELETE"),
    
    // Materials
    getMaterials: () => apiRequest("/materials"),
    getMaterialsByCourse: (courseId: string) => apiRequest(`/materials/course/${courseId}`),
    getMaterial: (id: string) => apiRequest(`/materials/${id}`),
    createMaterial: (data: any) => apiRequest("/materials", "POST", data),
    uploadMaterial: async (formData: FormData) => {
        const res = await fetch(`${API_URL}/upload-material`, {
            method: "POST",
            body: formData, // Don't set Content-Type, browser will set it with boundary
        });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Upload failed");
        }
        return res.json();
    },
    updateMaterial: (id: string, data: any) => apiRequest(`/materials/${id}`, "PUT", data),
    deleteMaterial: (id: string) => apiRequest(`/materials/${id}`, "DELETE"),
    
    // Ingest material into RAG (for existing materials)
    ingestMaterial: (id: string) => apiRequest(`/materials/${id}/ingest`, "POST"),
    
    // Ingest all materials for a course
    ingestAllCourseMaterials: (courseId: string) => apiRequest(`/courses/${courseId}/ingest-all-materials`, "POST"),

    // ===========================================
    // AI ENDPOINTS
    // ===========================================

    // AI Status
    getAIStatus: () => apiRequest("/ai/status"),

    // RAG Search
    ragSearch: (query: string, courseId?: string, courseName?: string, topK: number = 5) => 
        apiRequest("/ai/rag/search", "POST", { 
            query, 
            course_id: courseId, 
            course_name: courseName, 
            top_k: topK 
        }),

    // Deep Dive Explanation
    deepDive: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        level?: "beginner" | "intermediate" | "advanced";
        useRag?: boolean;
    }): Promise<DeepDiveResponse> => 
        apiRequest("/ai/deep-dive", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            level: options?.level || "intermediate",
            use_rag: options?.useRag ?? true
        }),

    // Flashcard Generation
    generateFlashcards: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        numCards?: number;
        useRag?: boolean;
    }): Promise<FlashcardResponse> => 
        apiRequest("/ai/flashcards", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            num_cards: options?.numCards || 10,
            use_rag: options?.useRag ?? true
        }),

    // QCM Quiz Generation
    generateQCM: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        numQuestions?: number;
        difficulty?: "beginner" | "intermediate" | "advanced";
        useRag?: boolean;
    }): Promise<QCMResponse> => 
        apiRequest("/ai/qcm/generate", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            num_questions: options?.numQuestions || 10,
            difficulty: options?.difficulty || "intermediate",
            use_rag: options?.useRag ?? true
        }),

    // Check QCM Answers
    checkQCM: (questions: QCMQuestion[], userAnswers: number[]): Promise<QCMCheckResponse> => 
        apiRequest("/ai/qcm/check", "POST", {
            questions,
            user_answers: userAnswers
        }),

    // Summary Generation
    generateSummary: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        maxLength?: "short" | "medium" | "long";
        useRag?: boolean;
    }): Promise<SummaryResponse> => 
        apiRequest("/ai/summary", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            max_length: options?.maxLength || "medium",
            use_rag: options?.useRag ?? true
        }),

    // Notes Generation
    generateNotes: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        style?: "structured" | "bullet" | "cornell";
        useRag?: boolean;
    }): Promise<NotesResponse> => 
        apiRequest("/ai/notes", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            style: options?.style || "structured",
            use_rag: options?.useRag ?? true
        }),

    // Lab Help
    labHelp: (labName: string, operation: "guide" | "debug" | "explain" | "similar", options?: {
        code?: string;
        error?: string;
        concept?: string;
    }): Promise<LabHelpResponse> => 
        apiRequest("/ai/lab/help", "POST", {
            lab_name: labName,
            operation,
            code: options?.code,
            error: options?.error,
            concept: options?.concept
        }),

    // General Chat
    chat: (message: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        conversationHistory?: { role: string; content: string }[];
        useRag?: boolean;
    }): Promise<ChatResponse> => 
        apiRequest("/ai/chat", "POST", {
            message,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            conversation_history: options?.conversationHistory || [],
            use_rag: options?.useRag ?? true
        }),

    // PDF Ingestion (called after file upload)
    ingestPdf: (filePath: string, courseId: string, courseName: string, materialId: string) => 
        apiRequest("/ai/ingest/pdf", "POST", {
            file_path: filePath,
            course_id: courseId,
            course_name: courseName,
            material_id: materialId
        }),

    // ===========================================
    // LEARNING PATH ENDPOINTS
    // ===========================================
    
    getLearningPath: (courseId: string): Promise<LearningPath | null> =>
        apiRequest(`/ai/learning-path/${courseId}`),
    
    generateLearningPath: (courseId: string, options?: {
        courseName?: string;
        materialIds?: string[];
        difficulty?: "beginner" | "intermediate" | "advanced";
        numNodes?: number;
    }): Promise<LearningPath> =>
        apiRequest("/ai/learning-path/generate", "POST", {
            course_id: courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            difficulty: options?.difficulty || "intermediate",
            num_nodes: options?.numNodes || 10
        }),
    
    completePathNode: (pathId: string, nodeId: string, score?: number): Promise<{ success: boolean; xp_earned: number; next_node_id: string | null; message: string }> =>
        apiRequest("/ai/learning-path/complete-node", "POST", {
            path_id: pathId,
            node_id: nodeId,
            score
        }),

    // ===========================================
    // LAB ENDPOINTS
    // ===========================================
    
    getLabsByCourse: (courseId: string): Promise<{ labs: Lab[] }> =>
        apiRequest(`/ai/labs/${courseId}`),
    
    generateLab: (options: {
        courseId: string;
        courseName?: string;
        topic?: string;
        materialIds?: string[];  // General course materials
        labMaterialIds?: string[];  // Lab-specific materials from teacher
        difficulty?: "beginner" | "intermediate" | "advanced";
        language?: string;
        numSteps?: number;
        mode?: "solve" | "create";  // solve uploaded lab or create new
    }): Promise<Lab> =>
        apiRequest("/ai/labs/generate", "POST", {
            course_id: options.courseId,
            course_name: options.courseName,
            topic: options.topic,
            material_ids: options.materialIds,
            lab_material_ids: options.labMaterialIds,
            difficulty: options.difficulty || "intermediate",
            language: options.language || "python",
            num_steps: options.numSteps || 5,
            mode: options.mode || "create"
        }),
    
    submitLab: (labId: string, stepId: string, code: string): Promise<{
        lab_id: string;
        step_id: string;
        is_correct: boolean;
        score: number;
        feedback: string;
        suggestions: string[];
        corrected_code?: string;
    }> =>
        apiRequest("/ai/labs/submit", "POST", { 
            lab_id: labId,
            step_id: stepId,
            code 
        }),
    
    getLabHint: (labId: string, stepId: string, currentCode?: string): Promise<{ hint: string; remaining_hints: number }> =>
        apiRequest("/ai/labs/hint", "POST", {
            lab_id: labId,
            step_id: stepId,
            current_code: currentCode
        }),

    // ===========================================
    // MOCK EXAM ENDPOINTS
    // ===========================================
    
    getMockExamsByCourse: (courseId: string): Promise<{ exams: MockExam[] }> =>
        apiRequest(`/ai/mock-exams/${courseId}`),
    
    generateMockExam: (options: {
        courseId: string;
        courseName?: string;
        materialIds?: string[];
        numQuestions?: number;
        durationMinutes?: number;
        difficulty?: "beginner" | "intermediate" | "advanced";
        questionTypes?: string[];
    }): Promise<MockExam> =>
        apiRequest("/ai/mock-exams/generate", "POST", {
            course_id: options.courseId,
            course_name: options.courseName,
            material_ids: options.materialIds,
            num_questions: options.numQuestions || 20,
            duration_minutes: options.durationMinutes || 60,
            difficulty: options.difficulty || "intermediate",
            question_types: options.questionTypes
        }),
    
    startMockExam: (examId: string): Promise<{ session_id: string; started_at: string; message: string }> =>
        apiRequest(`/ai/mock-exams/start?exam_id=${examId}`, "POST"),
    
    submitMockExam: (examId: string, answers: Record<string, string>, timeTakenSeconds: number): Promise<MockExamResult> =>
        apiRequest("/ai/mock-exams/submit", "POST", { 
            exam_id: examId,
            answers,
            time_taken_seconds: timeTakenSeconds
        }),
    
    // ===========================================
    // WITH MATERIALS ENDPOINTS (filtered by specific materials)
    // ===========================================
    
    deepDiveWithMaterials: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        level?: "beginner" | "intermediate" | "advanced";
        useRag?: boolean;
    }): Promise<DeepDiveResponse> =>
        apiRequest("/ai/deep-dive/with-materials", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            level: options?.level || "intermediate",
            use_rag: options?.useRag ?? true
        }),
    
    generateFlashcardsWithMaterials: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        numCards?: number;
        useRag?: boolean;
    }): Promise<FlashcardResponse> =>
        apiRequest("/ai/flashcards/with-materials", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            num_cards: options?.numCards || 10,
            use_rag: options?.useRag ?? true
        }),
    
    generateQCMWithMaterials: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        numQuestions?: number;
        difficulty?: "beginner" | "intermediate" | "advanced";
        useRag?: boolean;
    }): Promise<QCMResponse> =>
        apiRequest("/ai/qcm/with-materials", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            num_questions: options?.numQuestions || 10,
            difficulty: options?.difficulty || "intermediate",
            use_rag: options?.useRag ?? true
        }),
    
    generateSummaryWithMaterials: (topic: string, options?: {
        courseId?: string;
        courseName?: string;
        materialIds?: string[];
        maxLength?: "short" | "medium" | "long";
        useRag?: boolean;
    }): Promise<SummaryResponse> =>
        apiRequest("/ai/summary/with-materials", "POST", {
            topic,
            course_id: options?.courseId,
            course_name: options?.courseName,
            material_ids: options?.materialIds,
            max_length: options?.maxLength || "medium",
            use_rag: options?.useRag ?? true
        }),
};
