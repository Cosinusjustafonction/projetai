"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { 
    BookOpen, FileText, 
    Brain, Sparkles, BookMarked, ClipboardList, Zap,
    ChevronRight, MessageCircle, ArrowLeft, Loader2,
    CheckCircle, XCircle, RotateCcw, Send, Map, FlaskConical,
    GraduationCap, Lock, Star, Play, Clock, Target, Check, HelpCircle
} from "lucide-react";
import { 
    API, 
    Flashcard, 
    QCMQuestion, 
    DeepDiveResponse, 
    QCMCheckResponse, 
    SummaryResponse, 
    NotesResponse,
    LearningPath,
    LearningPathNode,
    Lab,
    MockExam,
    MockExamResult,
    ExamQuestion
} from "@/lib/api";

type AIToolMode = null | "deep-dive" | "flashcards" | "quiz" | "summary" | "notes" | "chat" | "learning-path" | "labs" | "mock-exam";

interface AITool {
    id: AIToolMode;
    name: string;
    icon: typeof Brain;
    color: string;
    description: string;
}

export default function CourseDetailPage() {
    const params = useParams();
    const router = useRouter();
    const courseId = params.courseId as string;
    
    const [course, setCourse] = useState<any>(null);
    const [materials, setMaterials] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    
    // AI Tool States
    const [activeTool, setActiveTool] = useState<AIToolMode>(null);
    const [aiLoading, setAiLoading] = useState(false);
    const [topicInput, setTopicInput] = useState("");
    
    // AI Results
    const [deepDiveResult, setDeepDiveResult] = useState<DeepDiveResponse | null>(null);
    const [flashcards, setFlashcards] = useState<Flashcard[]>([]);
    const [currentFlashcardIndex, setCurrentFlashcardIndex] = useState(0);
    const [showFlashcardBack, setShowFlashcardBack] = useState(false);
    const [quizQuestions, setQuizQuestions] = useState<QCMQuestion[]>([]);
    const [currentQuizIndex, setCurrentQuizIndex] = useState(0);
    const [userAnswers, setUserAnswers] = useState<number[]>([]);
    const [quizResult, setQuizResult] = useState<QCMCheckResponse | null>(null);
    const [summaryResult, setSummaryResult] = useState<SummaryResponse | null>(null);
    const [notesResult, setNotesResult] = useState<NotesResponse | null>(null);
    const [chatMessages, setChatMessages] = useState<{role: string; content: string}[]>([]);
    const [chatInput, setChatInput] = useState("");

    // Material Selection
    const [selectedMaterials, setSelectedMaterials] = useState<string[]>([]);
    const [showMaterialSelector, setShowMaterialSelector] = useState(false);

    // Learning Path States
    const [learningPath, setLearningPath] = useState<LearningPath | null>(null);
    const [activePathNode, setActivePathNode] = useState<LearningPathNode | null>(null);

    // Labs States
    const [labs, setLabs] = useState<Lab[]>([]);
    const [activeLab, setActiveLab] = useState<Lab | null>(null);
    const [labCode, setLabCode] = useState("");
    const [labMode, setLabMode] = useState<"solve" | "create">("create");
    const [selectedLabMaterials, setSelectedLabMaterials] = useState<string[]>([]);  // Lab-specific materials
    const [showLabSolution, setShowLabSolution] = useState<string | null>(null);  // Step ID to show solution

    // Mock Exam States
    const [mockExams, setMockExams] = useState<MockExam[]>([]);
    const [activeExam, setActiveExam] = useState<MockExam | null>(null);
    const [examQuestions, setExamQuestions] = useState<ExamQuestion[]>([]);
    const [examAnswers, setExamAnswers] = useState<number[]>([]);
    const [examResult, setExamResult] = useState<MockExamResult | null>(null);
    const [examTimeRemaining, setExamTimeRemaining] = useState(0);
    const [showExamAnswers, setShowExamAnswers] = useState(false);  // Reveal answers button

    // AI Tools available
    const aiTools: AITool[] = [
        { id: "learning-path", name: "Learning Path", icon: Map, color: "duo-green", description: "Follow your personalized journey" },
        { id: "deep-dive", name: "Deep Dive", icon: Brain, color: "duo-blue", description: "Get comprehensive explanations" },
        { id: "flashcards", name: "Flashcards", icon: Sparkles, color: "duo-orange", description: "Generate study flashcards" },
        { id: "quiz", name: "Quiz", icon: ClipboardList, color: "duo-green", description: "Test your knowledge" },
        { id: "labs", name: "Labs", icon: FlaskConical, color: "duo-purple", description: "Hands-on practice exercises" },
        { id: "mock-exam", name: "Mock Exam", icon: GraduationCap, color: "duo-red", description: "Full practice exams" },
        { id: "summary", name: "Summary", icon: BookOpen, color: "duo-purple", description: "Get quick summaries" },
        { id: "notes", name: "Notes", icon: BookMarked, color: "duo-orange", description: "Generate study notes" },
        { id: "chat", name: "AI Tutor", icon: MessageCircle, color: "duo-blue", description: "Chat with AI tutor" }
    ];

    useEffect(() => {
        fetchCourseDetails();
        fetchMaterials();
    }, [courseId]);

    const fetchCourseDetails = async () => {
        try {
            const data = await API.getCourse(courseId);
            setCourse(data);
        } catch (e) {
            console.error(e);
        }
    };

    const fetchMaterials = async () => {
        try {
            const data = await API.getMaterialsByCourse(courseId);
            setMaterials(data || []);
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const resetToolState = () => {
        setTopicInput("");
        setDeepDiveResult(null);
        setFlashcards([]);
        setCurrentFlashcardIndex(0);
        setShowFlashcardBack(false);
        setQuizQuestions([]);
        setCurrentQuizIndex(0);
        setUserAnswers([]);
        setQuizResult(null);
        setSummaryResult(null);
        setNotesResult(null);
        setSelectedMaterials([]);
        setShowMaterialSelector(false);
        setActivePathNode(null);
        setActiveLab(null);
        setLabCode("");
        setActiveExam(null);
        setExamQuestions([]);
        setExamAnswers([]);
        setExamResult(null);
    };

    const toggleMaterialSelection = (materialId: string) => {
        setSelectedMaterials(prev => 
            prev.includes(materialId) 
                ? prev.filter(id => id !== materialId)
                : [...prev, materialId]
        );
    };

    const selectAllMaterials = () => {
        setSelectedMaterials(materials.map(m => m.id));
    };

    const clearMaterialSelection = () => {
        setSelectedMaterials([]);
    };

    // Ingest all materials into RAG
    const [ingesting, setIngesting] = useState(false);
    const handleIngestAllMaterials = async () => {
        setIngesting(true);
        try {
            const result = await API.ingestAllCourseMaterials(courseId);
            alert(`✅ ${result.message}`);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setIngesting(false);
        }
    };

    const handleToolSelect = async (toolId: AIToolMode) => {
        resetToolState();
        setActiveTool(toolId);
        
        if (toolId === "chat") {
            setChatMessages([{
                role: "assistant",
                content: `Hello! I'm your AI tutor for ${course?.name || 'this course'}. Ask me anything about the course material!`
            }]);
        }
        
        // Load data for specific tools
        if (toolId === "learning-path") {
            try {
                setAiLoading(true);
                const path = await API.getLearningPath(courseId);
                setLearningPath(path);
            } catch (e) {
                // Path doesn't exist yet, will show generate option
                console.log("No learning path found");
            } finally {
                setAiLoading(false);
            }
        }
        
        if (toolId === "labs") {
            try {
                setAiLoading(true);
                const labsResponse = await API.getLabsByCourse(courseId);
                setLabs(labsResponse.labs || []);
            } catch (e) {
                console.log("No labs found");
            } finally {
                setAiLoading(false);
            }
        }
        
        if (toolId === "mock-exam") {
            try {
                setAiLoading(true);
                const examsResponse = await API.getMockExamsByCourse(courseId);
                setMockExams(examsResponse.exams || []);
            } catch (e) {
                console.log("No mock exams found");
            } finally {
                setAiLoading(false);
            }
        }
    };

    const closeTool = () => {
        setActiveTool(null);
        resetToolState();
        setChatMessages([]);
    };

    // Helper to get topic from selected materials or course name
    const getTopicFromContext = () => {
        if (selectedMaterials.length > 0) {
            const selectedMaterialNames = materials
                .filter(m => selectedMaterials.includes(m.id))
                .map(m => m.name || m.title)
                .join(", ");
            return selectedMaterialNames || course?.name || "Course content";
        }
        return course?.name || "Course content";
    };

    // AI Generation Handlers
    const handleDeepDive = async () => {
        const topic = getTopicFromContext();
        setAiLoading(true);
        try {
            const result = await API.deepDive(topic, {
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                level: "intermediate",
                useRag: true
            });
            setDeepDiveResult(result);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleGenerateFlashcards = async () => {
        const topic = getTopicFromContext();
        setAiLoading(true);
        try {
            const result = await API.generateFlashcards(topic, {
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                numCards: 10,
                useRag: true
            });
            setFlashcards(result.flashcards);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleGenerateQuiz = async () => {
        const topic = getTopicFromContext();
        setAiLoading(true);
        try {
            const result = await API.generateQCM(topic, {
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                numQuestions: 10,
                difficulty: "intermediate",
                useRag: true
            });
            setQuizQuestions(result.questions);
            setUserAnswers(new Array(result.questions.length).fill(-1));
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleSubmitQuiz = async () => {
        if (userAnswers.some(a => a === -1)) {
            alert("Please answer all questions!");
            return;
        }
        setAiLoading(true);
        try {
            const result = await API.checkQCM(quizQuestions, userAnswers);
            setQuizResult(result);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleGenerateSummary = async () => {
        const topic = getTopicFromContext();
        setAiLoading(true);
        try {
            const result = await API.generateSummary(topic, {
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                maxLength: "medium",
                useRag: true
            });
            setSummaryResult(result);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleGenerateNotes = async () => {
        const topic = getTopicFromContext();
        setAiLoading(true);
        try {
            const result = await API.generateNotes(topic, {
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                style: "structured",
                useRag: true
            });
            setNotesResult(result);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    // Learning Path Handlers
    const handleGenerateLearningPath = async () => {
        setAiLoading(true);
        try {
            const path = await API.generateLearningPath(courseId, {
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                difficulty: "intermediate"
            });
            setLearningPath(path);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleCompleteNode = async (nodeId: string, score?: number) => {
        if (!learningPath) return;
        try {
            const result = await API.completePathNode(learningPath.id, nodeId, score);
            // Update the path locally
            if (learningPath) {
                const updatedNodes = learningPath.nodes.map(n => {
                    if (n.id === nodeId) return { ...n, status: "completed" as const };
                    if (n.id === result.next_node_id) return { ...n, status: "available" as const };
                    return n;
                });
                setLearningPath({
                    ...learningPath,
                    nodes: updatedNodes,
                    earned_xp: learningPath.earned_xp + result.xp_earned,
                    current_node_id: result.next_node_id || learningPath.current_node_id
                });
            }
            setActivePathNode(null);
        } catch (e: any) {
            alert("Error: " + e.message);
        }
    };

    // Lab Handlers
    const handleGenerateLab = async () => {
        const topic = getTopicFromContext();
        setAiLoading(true);
        try {
            const lab = await API.generateLab({
                courseId,
                courseName: course?.name,
                topic: topic,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                difficulty: "intermediate"
            });
            setLabs(prev => [...prev, lab]);
            setActiveLab(lab);
            // Set starter code from first step if available
            const firstStep = lab.steps?.[0];
            setLabCode(firstStep?.starter_code || "");
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    // Lab Handlers with mode support
    const handleGenerateLabWithMode = async (mode: "solve" | "create") => {
        setAiLoading(true);
        try {
            const lab = await API.generateLab({
                courseId,
                courseName: course?.name,
                topic: getTopicFromContext(),
                materialIds: mode === "create" ? (selectedMaterials.length > 0 ? selectedMaterials : undefined) : undefined,
                labMaterialIds: mode === "solve" ? (selectedLabMaterials.length > 0 ? selectedLabMaterials : undefined) : undefined,
                difficulty: "intermediate",
                mode: mode
            });
            setLabs(prev => [...prev, lab]);
            setActiveLab(lab);
            const firstStep = lab.steps?.[0];
            setLabCode(firstStep?.starter_code || "");
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleSubmitLab = async () => {
        if (!activeLab) return;
        const currentStep = activeLab.steps?.[0];
        if (!currentStep) return;
        
        setAiLoading(true);
        try {
            const result = await API.submitLab(activeLab.id, currentStep.id, labCode);
            alert(`Lab ${result.is_correct ? 'Passed' : 'Needs Work'}! Score: ${(result.score * 100).toFixed(0)}%\n\nFeedback: ${result.feedback}`);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    // Mock Exam Handlers
    const handleGenerateMockExam = async () => {
        setAiLoading(true);
        try {
            const exam = await API.generateMockExam({
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                numQuestions: 30,
                durationMinutes: 60,
                difficulty: "intermediate"
            });
            setMockExams(prev => [...prev, exam]);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    const handleStartExam = async (exam: MockExam) => {
        setAiLoading(true);
        try {
            await API.startMockExam(exam.id);
            setActiveExam(exam);
            // Use the questions from the exam directly
            setExamQuestions(exam.questions);
            setShowExamAnswers(false);  // Hide answers initially
            setExamTimeRemaining(exam.duration_minutes * 60);
        } catch (e: any) {
            alert("Error: " + e.message);
        } finally {
            setAiLoading(false);
        }
    };

    // For written exams, we don't submit - students reveal answers to self-check
    const handleRevealExamAnswers = () => {
        setShowExamAnswers(true);
    };

    const handleCloseExam = () => {
        setActiveExam(null);
        setExamQuestions([]);
        setShowExamAnswers(false);
    };

    const handleSendChat = async () => {
        if (!chatInput.trim()) return;
        const userMessage = chatInput;
        setChatInput("");
        setChatMessages(prev => [...prev, { role: "user", content: userMessage }]);
        setAiLoading(true);
        
        try {
            const result = await API.chat(userMessage, {
                courseId,
                courseName: course?.name,
                materialIds: selectedMaterials.length > 0 ? selectedMaterials : undefined,
                conversationHistory: chatMessages,
                useRag: true
            });
            setChatMessages(prev => [...prev, { role: "assistant", content: result.message }]);
        } catch (e: any) {
            setChatMessages(prev => [...prev, { role: "assistant", content: "Sorry, I encountered an error. Please try again." }]);
        } finally {
            setAiLoading(false);
        }
    };

    // Material Selector Component
    const renderMaterialSelector = () => (
        <div className="duo-card mb-4">
            <div className="flex items-center justify-between mb-3">
                <h4 className="font-bold text-primary flex items-center gap-2">
                    <FileText size={18} className="text-[#1cb0f6]" />
                    Select Resources
                </h4>
                <div className="flex gap-2 items-center">
                    <button 
                        onClick={handleIngestAllMaterials}
                        disabled={ingesting}
                        className="text-xs font-bold text-[#ff9600] hover:underline disabled:opacity-50 flex items-center gap-1"
                        title="Process all PDFs for AI learning"
                    >
                        {ingesting ? <Loader2 size={12} className="animate-spin" /> : <Zap size={12} />}
                        Index PDFs
                    </button>
                    <span className="text-gray-300">|</span>
                    <button 
                        onClick={selectAllMaterials}
                        className="text-xs font-bold text-[#1cb0f6] hover:underline"
                    >
                        Select All
                    </button>
                    <button 
                        onClick={clearMaterialSelection}
                        className="text-xs font-bold text-secondary hover:text-primary"
                    >
                        Clear
                    </button>
                </div>
            </div>
            {materials.length === 0 ? (
                <p className="text-sm text-muted">No materials available</p>
            ) : (
                <div className="space-y-2 max-h-40 overflow-y-auto">
                    {materials.map((m) => (
                        <label 
                            key={m.id} 
                            className={`flex items-center gap-3 p-2 rounded-lg cursor-pointer transition-all ${
                                selectedMaterials.includes(m.id) 
                                    ? 'bg-[#58cc02]/10 border-2 border-[#58cc02]' 
                                    : 'bg-secondary hover:bg-tertiary border-2 border-transparent'
                            }`}
                        >
                            <input
                                type="checkbox"
                                checked={selectedMaterials.includes(m.id)}
                                onChange={() => toggleMaterialSelection(m.id)}
                                className="w-4 h-4 accent-[#58cc02]"
                            />
                            <div className="flex-1 min-w-0">
                                <p className="font-medium text-primary text-sm truncate">{m.title}</p>
                                <p className="text-xs text-muted">{m.material_type}</p>
                            </div>
                            {selectedMaterials.includes(m.id) && (
                                <Check size={16} className="text-[#58cc02]" />
                            )}
                        </label>
                    ))}
                </div>
            )}
            {selectedMaterials.length > 0 && (
                <p className="text-xs text-[#58cc02] mt-2 font-medium">
                    {selectedMaterials.length} resource{selectedMaterials.length > 1 ? 's' : ''} selected
                </p>
            )}
        </div>
    );

    // Render generate button with material selector (NO topic input required)
    const renderGenerateSection = (onGenerate: () => void, buttonText: string, description: string) => (
        <div className="space-y-4">
            <div className="duo-card bg-gradient-to-r from-[#58cc02]/10 to-[#1cb0f6]/10 border-[#58cc02]/30">
                <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-xl bg-[#58cc02] flex items-center justify-center text-white shrink-0">
                        <Sparkles size={20} />
                    </div>
                    <div>
                        <h4 className="font-bold text-primary">{buttonText}</h4>
                        <p className="text-sm text-secondary mt-1">{description}</p>
                    </div>
                </div>
            </div>
            
            {materials.length > 0 && renderMaterialSelector()}
            
            <button
                onClick={onGenerate}
                disabled={aiLoading}
                className="btn-duo btn-duo-green w-full disabled:opacity-50"
            >
                {aiLoading ? (
                    <span className="flex items-center justify-center gap-2">
                        <Loader2 className="animate-spin" size={20} /> Generating...
                    </span>
                ) : (
                    <span className="flex items-center justify-center gap-2">
                        <Sparkles size={20} /> {buttonText}
                    </span>
                )}
            </button>
        </div>
    );

    // Keep the old one for backward compatibility but make topic optional
    const renderTopicInput = (onGenerate: () => void, placeholder: string, showMaterials: boolean = true) => (
        <div className="space-y-4">
            {showMaterials && materials.length > 0 && renderMaterialSelector()}
            <button
                onClick={onGenerate}
                disabled={aiLoading}
                className="btn-duo btn-duo-green w-full disabled:opacity-50"
            >
                {aiLoading ? (
                    <span className="flex items-center justify-center gap-2">
                        <Loader2 className="animate-spin" size={20} /> Generating...
                    </span>
                ) : (
                    <span className="flex items-center justify-center gap-2">
                        <Sparkles size={20} /> Generate from Resources
                    </span>
                )}
            </button>
        </div>
    );

    // Helper to render markdown-like content beautifully
    const renderFormattedContent = (content: string) => {
        // Split into paragraphs and format
        const sections = content.split(/\n\n+/);
        
        return (
            <div className="space-y-4">
                {sections.map((section, idx) => {
                    const trimmed = section.trim();
                    if (!trimmed) return null;
                    
                    // Check for headers (lines starting with # or **Title**)
                    if (trimmed.startsWith('# ')) {
                        return (
                            <h2 key={idx} className="text-2xl font-black text-primary mt-6 mb-3">
                                {trimmed.replace(/^#+\s*/, '')}
                            </h2>
                        );
                    }
                    if (trimmed.startsWith('## ')) {
                        return (
                            <h3 key={idx} className="text-xl font-bold text-primary mt-5 mb-2">
                                {trimmed.replace(/^#+\s*/, '')}
                            </h3>
                        );
                    }
                    if (trimmed.startsWith('### ')) {
                        return (
                            <h4 key={idx} className="text-lg font-bold text-primary mt-4 mb-2">
                                {trimmed.replace(/^#+\s*/, '')}
                            </h4>
                        );
                    }
                    
                    // Check for numbered list (1. 2. 3.)
                    if (/^\d+\.\s/.test(trimmed)) {
                        const items = trimmed.split(/\n/).filter(l => l.trim());
                        return (
                            <ol key={idx} className="list-decimal list-inside space-y-2 ml-2">
                                {items.map((item, i) => (
                                    <li key={i} className="text-secondary leading-relaxed">
                                        <span className="font-medium text-primary">
                                            {item.replace(/^\d+\.\s*/, '')}
                                        </span>
                                    </li>
                                ))}
                            </ol>
                        );
                    }
                    
                    // Check for bullet list
                    if (/^[-•*]\s/.test(trimmed)) {
                        const items = trimmed.split(/\n/).filter(l => l.trim());
                        return (
                            <ul key={idx} className="space-y-2 ml-2">
                                {items.map((item, i) => (
                                    <li key={i} className="flex items-start gap-2">
                                        <span className="text-[#58cc02] mt-1">•</span>
                                        <span className="text-secondary leading-relaxed">
                                            {item.replace(/^[-•*]\s*/, '')}
                                        </span>
                                    </li>
                                ))}
                            </ul>
                        );
                    }
                    
                    // Bold text (**text**)
                    const formattedText = trimmed.split(/(\*\*[^*]+\*\*)/).map((part, i) => {
                        if (part.startsWith('**') && part.endsWith('**')) {
                            return <strong key={i} className="font-bold text-primary">{part.slice(2, -2)}</strong>;
                        }
                        return part;
                    });
                    
                    // Regular paragraph
                    return (
                        <p key={idx} className="text-secondary leading-relaxed text-base">
                            {formattedText}
                        </p>
                    );
                })}
            </div>
        );
    };

    const renderDeepDive = () => (
        <div className="space-y-6">
            {!deepDiveResult ? (
                renderTopicInput(handleDeepDive, "Deep Dive Exploration")
            ) : (
                <div className="space-y-4">
                    <div className="flex justify-between items-center">
                        <h3 className="text-xl font-black text-primary">{deepDiveResult.topic}</h3>
                        <button onClick={() => setDeepDiveResult(null)} className="text-secondary hover:text-primary transition-colors">
                            <RotateCcw size={20} />
                        </button>
                    </div>
                    <div className="duo-card">
                        {renderFormattedContent(deepDiveResult.explanation)}
                    </div>
                    {deepDiveResult.key_points.length > 0 && (
                        <div className="duo-card bg-linear-to-r from-[#58cc02]/10 to-transparent border-l-4 border-[#58cc02]">
                            <h4 className="font-bold text-primary mb-3 flex items-center gap-2">
                                <Sparkles className="text-[#58cc02]" size={18} />
                                Key Takeaways
                            </h4>
                            <ul className="space-y-3">
                                {deepDiveResult.key_points.map((point, i) => (
                                    <li key={i} className="flex items-start gap-3">
                                        <CheckCircle className="text-[#58cc02] shrink-0 mt-0.5" size={18} />
                                        <span className="text-secondary leading-relaxed">{point}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    const renderFlashcards = () => (
        <div className="space-y-6">
            {flashcards.length === 0 ? (
                renderTopicInput(handleGenerateFlashcards, "Generate Flashcards")
            ) : (
                <div className="space-y-4">
                    <div className="flex justify-between items-center">
                        <span className="text-sm font-bold text-secondary">
                            Card {currentFlashcardIndex + 1} of {flashcards.length}
                        </span>
                        <button onClick={() => { setFlashcards([]); setCurrentFlashcardIndex(0); }} className="text-secondary hover:text-primary transition-colors">
                            <RotateCcw size={20} />
                        </button>
                    </div>
                    
                    <div
                        onClick={() => setShowFlashcardBack(!showFlashcardBack)}
                        className="duo-card cursor-pointer min-h-50 flex items-center justify-center text-center transition-all hover:scale-[1.02] bg-linear-to-br from-white to-gray-50 dark:from-gray-800 dark:to-gray-900"
                    >
                        <div className="p-4">
                            <p className="text-xs font-bold uppercase text-muted mb-3 flex items-center justify-center gap-2">
                                {showFlashcardBack ? <CheckCircle size={14} className="text-[#58cc02]" /> : <HelpCircle size={14} className="text-[#1cb0f6]" />}
                                {showFlashcardBack ? "Answer" : "Question"} (tap to flip)
                            </p>
                            <div className="text-xl font-bold text-primary leading-relaxed">
                                {renderFormattedContent(showFlashcardBack ? flashcards[currentFlashcardIndex].back : flashcards[currentFlashcardIndex].front)}
                            </div>
                            {showFlashcardBack && flashcards[currentFlashcardIndex].hint && (
                                <p className="text-sm text-muted mt-4 italic">💡 {flashcards[currentFlashcardIndex].hint}</p>
                            )}
                        </div>
                    </div>

                    <div className="flex gap-3">
                        <button
                            onClick={() => { setCurrentFlashcardIndex(Math.max(0, currentFlashcardIndex - 1)); setShowFlashcardBack(false); }}
                            disabled={currentFlashcardIndex === 0}
                            className="btn-duo btn-duo-outline flex-1 disabled:opacity-50"
                        >
                            Previous
                        </button>
                        <button
                            onClick={() => { setCurrentFlashcardIndex(Math.min(flashcards.length - 1, currentFlashcardIndex + 1)); setShowFlashcardBack(false); }}
                            disabled={currentFlashcardIndex === flashcards.length - 1}
                            className="btn-duo btn-duo-green flex-1 disabled:opacity-50"
                        >
                            Next
                        </button>
                    </div>

                    <div className="flex justify-center gap-1.5 flex-wrap">
                        {flashcards.map((_, i) => (
                            <button
                                key={i}
                                onClick={() => { setCurrentFlashcardIndex(i); setShowFlashcardBack(false); }}
                                className={`w-2.5 h-2.5 rounded-full transition-all ${i === currentFlashcardIndex ? 'bg-[#58cc02] w-6' : 'bg-gray-300 dark:bg-gray-600'}`}
                            />
                        ))}
                    </div>
                </div>
            )}
        </div>
    );

    const renderQuiz = () => (
        <div className="space-y-6">
            {quizQuestions.length === 0 ? (
                renderTopicInput(handleGenerateQuiz, "Generate Quiz Questions")
            ) : quizResult ? (
                <div className="space-y-4">
                    <div className="duo-card text-center bg-linear-to-br from-[#58cc02]/10 to-[#1cb0f6]/10">
                        <div className="text-6xl mb-4">{quizResult.score_percentage >= 80 ? '🏆' : quizResult.score_percentage >= 60 ? '👍' : '💪'}</div>
                        <h3 className="text-2xl font-black text-primary mb-2">Quiz Complete!</h3>
                        <p className="text-5xl font-black text-[#58cc02]">{quizResult.score_percentage.toFixed(0)}%</p>
                        <p className="text-secondary mt-2">{quizResult.correct_count}/{quizResult.total_questions} correct</p>
                        <div className="inline-flex items-center gap-2 mt-3 px-4 py-2 bg-[#ff9600]/20 rounded-full">
                            <Zap className="text-[#ff9600]" size={18} />
                            <span className="text-[#ff9600] font-bold">+{quizResult.xp_earned} XP</span>
                        </div>
                    </div>
                    
                    <div className="space-y-3">
                        {quizResult.results.map((r: any, i: number) => (
                            <div key={i} className={`duo-card ${r.is_correct ? 'border-l-4 border-l-[#58cc02] bg-[#58cc02]/5' : 'border-l-4 border-l-[#ff4b4b] bg-[#ff4b4b]/5'}`}>
                                <div className="flex items-start gap-3">
                                    {r.is_correct ? (
                                        <CheckCircle className="text-[#58cc02] shrink-0 mt-0.5" size={22} />
                                    ) : (
                                        <XCircle className="text-[#ff4b4b] shrink-0 mt-0.5" size={22} />
                                    )}
                                    <div className="flex-1">
                                        <p className="font-bold text-primary leading-relaxed">{r.question}</p>
                                        <p className="text-sm text-secondary mt-2 leading-relaxed">{r.explanation}</p>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                    
                    <button onClick={() => { setQuizQuestions([]); setQuizResult(null); }} className="btn-duo btn-duo-green w-full">
                        <RotateCcw size={18} className="mr-2" />
                        Try Another Quiz
                    </button>
                </div>
            ) : (
                <div className="space-y-4">
                    <div className="flex justify-between items-center">
                        <span className="text-sm font-bold text-secondary">
                            Question {currentQuizIndex + 1} of {quizQuestions.length}
                        </span>
                        <div className="duo-progress w-32">
                            <div className="duo-progress-fill" style={{ width: `${((currentQuizIndex + 1) / quizQuestions.length) * 100}%` }} />
                        </div>
                    </div>

                    <div className="duo-card">
                        <p className="text-lg font-bold text-primary mb-4">{quizQuestions[currentQuizIndex].question}</p>
                        <div className="space-y-2">
                            {quizQuestions[currentQuizIndex].choices.map((choice, i) => (
                                <button
                                    key={i}
                                    onClick={() => {
                                        const newAnswers = [...userAnswers];
                                        newAnswers[currentQuizIndex] = i;
                                        setUserAnswers(newAnswers);
                                    }}
                                    className={`w-full text-left p-4 rounded-xl border-2 transition-all font-medium ${
                                        userAnswers[currentQuizIndex] === i
                                            ? 'border-[#58cc02] bg-[#58cc02]/10 text-primary'
                                            : 'border-gray-200 dark:border-gray-700 hover:border-[#1cb0f6] text-secondary'
                                    }`}
                                >
                                    <span className="font-bold mr-2">{String.fromCharCode(65 + i)}.</span>
                                    {choice}
                                </button>
                            ))}
                        </div>
                    </div>

                    <div className="flex gap-3">
                        <button
                            onClick={() => setCurrentQuizIndex(Math.max(0, currentQuizIndex - 1))}
                            disabled={currentQuizIndex === 0}
                            className="btn-duo btn-duo-outline flex-1 disabled:opacity-50"
                        >
                            Previous
                        </button>
                        {currentQuizIndex === quizQuestions.length - 1 ? (
                            <button onClick={handleSubmitQuiz} disabled={aiLoading} className="btn-duo btn-duo-green flex-1">
                                {aiLoading ? <Loader2 className="animate-spin" size={20} /> : "Submit Quiz"}
                            </button>
                        ) : (
                            <button
                                onClick={() => setCurrentQuizIndex(Math.min(quizQuestions.length - 1, currentQuizIndex + 1))}
                                className="btn-duo btn-duo-green flex-1"
                            >
                                Next
                            </button>
                        )}
                    </div>
                </div>
            )}
        </div>
    );

    const renderSummary = () => (
        <div className="space-y-6">
            {!summaryResult ? (
                renderTopicInput(handleGenerateSummary, "Generate Summary")
            ) : (
                <div className="space-y-4">
                    <div className="flex justify-between items-center">
                        <h3 className="text-xl font-black text-primary">{summaryResult.topic}</h3>
                        <button onClick={() => setSummaryResult(null)} className="text-secondary hover:text-primary transition-colors">
                            <RotateCcw size={20} />
                        </button>
                    </div>
                    <div className="duo-card">
                        {renderFormattedContent(summaryResult.summary)}
                    </div>
                    {summaryResult.key_points.length > 0 && (
                        <div className="duo-card bg-linear-to-r from-[#1cb0f6]/10 to-transparent border-l-4 border-[#1cb0f6]">
                            <h4 className="font-bold text-primary mb-3 flex items-center gap-2">
                                <Target className="text-[#1cb0f6]" size={18} />
                                Key Points
                            </h4>
                            <ul className="space-y-3">
                                {summaryResult.key_points.map((point, i) => (
                                    <li key={i} className="flex items-start gap-3">
                                        <span className="w-6 h-6 rounded-full bg-[#1cb0f6]/20 text-[#1cb0f6] flex items-center justify-center text-xs font-bold shrink-0">
                                            {i + 1}
                                        </span>
                                        <span className="text-secondary leading-relaxed">{point}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    const renderNotes = () => (
        <div className="space-y-6">
            {!notesResult ? (
                renderTopicInput(handleGenerateNotes, "Generate Study Notes")
            ) : (
                <div className="space-y-4">
                    <div className="flex justify-between items-center">
                        <h3 className="text-xl font-black text-primary">{notesResult.topic}</h3>
                        <button onClick={() => setNotesResult(null)} className="text-secondary hover:text-primary transition-colors">
                            <RotateCcw size={20} />
                        </button>
                    </div>
                    <div className="duo-card bg-[#fffbeb] dark:bg-yellow-900/20 border-l-4 border-[#f59e0b]">
                        <div className="flex items-center gap-2 mb-3">
                            <BookMarked className="text-[#f59e0b]" size={18} />
                            <span className="font-bold text-primary">Study Notes</span>
                        </div>
                        {renderFormattedContent(notesResult.notes)}
                    </div>
                </div>
            )}
        </div>
    );

    const renderChat = () => (
        <div className="flex flex-col h-[500px]">
            <div className="flex-1 overflow-y-auto space-y-3 mb-4">
                {chatMessages.map((msg, i) => (
                    <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                        <div className={`max-w-[80%] p-3 rounded-2xl ${
                            msg.role === "user"
                                ? "bg-[#58cc02] text-white rounded-br-none"
                                : "bg-gray-100 dark:bg-gray-800 border-2 border-gray-200 dark:border-gray-700 rounded-bl-none text-primary"
                        }`}>
                            <p className="text-sm">{msg.content}</p>
                        </div>
                    </div>
                ))}
                {aiLoading && (
                    <div className="flex justify-start">
                        <div className="bg-gray-100 dark:bg-gray-800 border-2 border-gray-200 dark:border-gray-700 p-3 rounded-2xl rounded-bl-none">
                            <Loader2 className="animate-spin text-[#1cb0f6]" size={20} />
                        </div>
                    </div>
                )}
            </div>

            <div className="flex gap-2">
                <input
                    type="text"
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    placeholder="Ask anything..."
                    className="duo-input flex-1"
                    onKeyDown={(e) => e.key === "Enter" && handleSendChat()}
                />
                <button onClick={handleSendChat} disabled={aiLoading || !chatInput.trim()} className="btn-duo btn-duo-green px-4">
                    <Send size={20} />
                </button>
            </div>
        </div>
    );

    // Learning Path Render - Duolingo Style
    const renderLearningPath = () => (
        <div className="space-y-6">
            {!learningPath ? (
                <div className="text-center py-8">
                    {materials.length > 0 && renderMaterialSelector()}
                    <div className="duo-card bg-linear-to-br from-[#58cc02]/10 to-[#1cb0f6]/10 mt-4">
                        <Map size={56} className="mx-auto text-[#58cc02] mb-4" />
                        <h3 className="text-2xl font-black text-primary mb-2">Generate Your Learning Path</h3>
                        <p className="text-secondary mb-6 max-w-md mx-auto">Create a personalized learning journey based on your selected course materials</p>
                        <button
                            onClick={handleGenerateLearningPath}
                            disabled={aiLoading}
                            className="btn-duo btn-duo-green px-8"
                        >
                            {aiLoading ? (
                                <span className="flex items-center justify-center gap-2">
                                    <Loader2 className="animate-spin" size={20} /> Creating Path...
                                </span>
                            ) : (
                                <span className="flex items-center justify-center gap-2">
                                    <Sparkles size={20} /> Generate Learning Path
                                </span>
                            )}
                        </button>
                    </div>
                </div>
            ) : (
                <div className="relative">
                    {/* Progress Header */}
                    <div className="duo-card mb-6 bg-linear-to-r from-[#58cc02]/10 to-transparent border-l-4 border-[#58cc02]">
                        <div className="flex items-center justify-between mb-3">
                            <span className="font-bold text-primary flex items-center gap-2">
                                <Star className="text-[#ff9600]" size={18} />
                                Your Progress
                            </span>
                            <span className="text-[#58cc02] font-black text-lg">{learningPath.progress_percentage.toFixed(0)}%</span>
                        </div>
                        <div className="duo-progress h-3">
                            <div className="duo-progress-fill" style={{ width: `${learningPath.progress_percentage}%` }} />
                        </div>
                        <div className="flex items-center justify-between mt-3 text-sm">
                            <span className="text-secondary flex items-center gap-1">
                                <Zap className="text-[#ff9600]" size={14} />
                                {learningPath.earned_xp} / {learningPath.total_xp} XP
                            </span>
                            <button onClick={() => setLearningPath(null)} className="text-secondary hover:text-primary transition-colors">
                                <RotateCcw size={16} />
                            </button>
                        </div>
                    </div>

                    {/* Path Nodes - Duolingo Style */}
                    <div className="flex flex-col items-center gap-4 py-4">
                        {learningPath.nodes.map((node, index) => {
                            const isLocked = node.status === "locked";
                            const isCompleted = node.status === "completed";
                            const isAvailable = node.status === "available";
                            const isCurrent = node.id === learningPath.current_node_id;
                            
                            return (
                                <div key={node.id} className="relative">
                                    {/* Connector Line */}
                                    {index > 0 && (
                                        <div className={`absolute -top-4 left-1/2 w-1 h-4 -translate-x-1/2 ${
                                            isCompleted || isAvailable ? 'bg-[#58cc02]' : 'bg-gray-300 dark:bg-gray-600'
                                        }`} />
                                    )}
                                    
                                    {/* Node */}
                                    <button
                                        onClick={() => !isLocked && setActivePathNode(node)}
                                        disabled={isLocked}
                                        className={`relative w-20 h-20 rounded-full flex items-center justify-center transition-all ${
                                            isCompleted 
                                                ? 'bg-[#58cc02] text-white shadow-lg shadow-[#58cc02]/30' 
                                                : isAvailable || isCurrent
                                                    ? 'bg-[#1cb0f6] text-white shadow-lg shadow-[#1cb0f6]/30 animate-pulse'
                                                    : 'bg-gray-200 dark:bg-gray-700 text-gray-400'
                                        }`}
                                    >
                                        {isCompleted ? (
                                            <CheckCircle size={32} />
                                        ) : isLocked ? (
                                            <Lock size={24} />
                                        ) : node.type === "quiz" ? (
                                            <ClipboardList size={28} />
                                        ) : node.type === "milestone" ? (
                                            <Star size={28} />
                                        ) : (
                                            <Play size={28} />
                                        )}
                                        
                                        {/* XP Badge */}
                                        {!isLocked && (
                                            <span className="absolute -bottom-1 -right-1 bg-[#ff9600] text-white text-xs font-bold px-2 py-0.5 rounded-full">
                                                +{node.xp_reward}
                                            </span>
                                        )}
                                    </button>
                                    
                                    {/* Node Title */}
                                    <p className={`text-center text-sm font-bold mt-2 max-w-24 ${
                                        isLocked ? 'text-muted' : 'text-primary'
                                    }`}>
                                        {node.title}
                                    </p>
                                </div>
                            );
                        })}
                    </div>

                    {/* Active Node Modal - Shows Full Content */}
                    {activePathNode && (
                        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto">
                            <div className="duo-card max-w-2xl w-full max-h-[90vh] overflow-y-auto my-4">
                                {/* Header */}
                                <div className="flex items-start justify-between mb-4">
                                    <div>
                                        <span className={`text-xs font-bold px-2 py-1 rounded-full mb-2 inline-block ${
                                            activePathNode.type === 'lesson' ? 'bg-[#1cb0f6]/20 text-[#1cb0f6]' :
                                            activePathNode.type === 'quiz' ? 'bg-[#ff9600]/20 text-[#ff9600]' :
                                            activePathNode.type === 'practice' ? 'bg-[#9333ea]/20 text-[#9333ea]' :
                                            'bg-[#58cc02]/20 text-[#58cc02]'
                                        }`}>
                                            {activePathNode.type.toUpperCase()}
                                        </span>
                                        <h3 className="text-xl font-black text-primary">{activePathNode.title}</h3>
                                        <p className="text-secondary text-sm">{activePathNode.description}</p>
                                    </div>
                                    <button onClick={() => setActivePathNode(null)} className="text-muted hover:text-primary">
                                        <XCircle size={24} />
                                    </button>
                                </div>
                                
                                {/* XP Badge */}
                                <div className="inline-flex items-center gap-2 mb-4 p-2 bg-[#ff9600]/10 rounded-lg">
                                    <Star className="text-[#ff9600]" size={18} />
                                    <span className="font-bold text-[#ff9600]">+{activePathNode.xp_reward} XP</span>
                                </div>

                                {/* Node Content Based on Type */}
                                <div className="space-y-4">
                                    {/* Lesson Content */}
                                    {activePathNode.type === 'lesson' && activePathNode.content?.lesson_text && (
                                        <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl">
                                            <h4 className="font-bold text-primary mb-3 flex items-center gap-2">
                                                <BookOpen className="text-[#1cb0f6]" size={18} />
                                                Lesson Content
                                            </h4>
                                            <div className="prose dark:prose-invert max-w-none">
                                                {renderFormattedContent(activePathNode.content.lesson_text)}
                                            </div>
                                        </div>
                                    )}

                                    {/* Quiz Questions */}
                                    {activePathNode.type === 'quiz' && activePathNode.content?.quiz_questions && (
                                        <div className="space-y-4">
                                            <h4 className="font-bold text-primary flex items-center gap-2">
                                                <ClipboardList className="text-[#ff9600]" size={18} />
                                                Quiz Questions
                                            </h4>
                                            {activePathNode.content.quiz_questions.map((q, idx) => (
                                                <div key={idx} className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl">
                                                    <p className="font-medium text-primary mb-3">{idx + 1}. {q.question}</p>
                                                    <div className="space-y-2">
                                                        {q.options?.map((opt, optIdx) => (
                                                            <div key={optIdx} className={`p-2 rounded-lg text-sm ${
                                                                optIdx === q.correct_answer 
                                                                    ? 'bg-[#58cc02]/20 text-[#58cc02] font-bold' 
                                                                    : 'text-secondary'
                                                            }`}>
                                                                {String.fromCharCode(65 + optIdx)}. {opt}
                                                                {optIdx === q.correct_answer && ' ✓'}
                                                            </div>
                                                        ))}
                                                    </div>
                                                    {q.explanation && (
                                                        <p className="text-xs text-muted mt-2 italic">💡 {q.explanation}</p>
                                                    )}
                                                </div>
                                            ))}
                                        </div>
                                    )}

                                    {/* Practice Exercises */}
                                    {activePathNode.type === 'practice' && activePathNode.content?.practice_exercises && (
                                        <div className="space-y-4">
                                            <h4 className="font-bold text-primary flex items-center gap-2">
                                                <Target className="text-[#9333ea]" size={18} />
                                                Practice Exercises
                                            </h4>
                                            {activePathNode.content.practice_exercises.map((ex, idx) => (
                                                <div key={idx} className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl">
                                                    <p className="font-medium text-primary mb-2">Exercise {idx + 1}: {ex.task}</p>
                                                    {ex.hints && ex.hints.length > 0 && (
                                                        <div className="mb-3">
                                                            <span className="text-xs font-bold text-[#ff9600]">Hints:</span>
                                                            <ul className="list-disc list-inside text-sm text-muted">
                                                                {ex.hints.map((hint, hIdx) => (
                                                                    <li key={hIdx}>{hint}</li>
                                                                ))}
                                                            </ul>
                                                        </div>
                                                    )}
                                                    <div className="p-3 bg-[#58cc02]/10 border-l-4 border-[#58cc02] rounded-r-lg">
                                                        <span className="text-xs font-bold text-[#58cc02]">Solution:</span>
                                                        <p className="text-sm text-secondary">{ex.solution}</p>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}

                                    {/* Milestone Summary */}
                                    {activePathNode.type === 'milestone' && activePathNode.content?.milestone_summary && (
                                        <div className="p-6 bg-linear-to-br from-[#58cc02]/10 to-[#ff9600]/10 rounded-xl text-center">
                                            <div className="text-4xl mb-3">🏆</div>
                                            <h4 className="font-black text-primary text-lg mb-2">Milestone Reached!</h4>
                                            <p className="text-secondary">{activePathNode.content.milestone_summary}</p>
                                        </div>
                                    )}
                                </div>

                                {/* Action Buttons */}
                                <div className="flex gap-3 mt-6">
                                    <button onClick={() => setActivePathNode(null)} className="btn-duo btn-duo-outline flex-1">
                                        Close
                                    </button>
                                    <button 
                                        onClick={() => handleCompleteNode(activePathNode.id)}
                                        className="btn-duo btn-duo-green flex-1"
                                    >
                                        <CheckCircle size={18} className="mr-2" />
                                        Complete & Earn XP
                                    </button>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    // Labs Render - Updated with Solve/Create modes and separated lab resources
    const renderLabs = () => {
        // Separate lab materials (PDFs with "lab" in name) from regular materials
        const labMaterials = materials.filter(m => 
            m.name?.toLowerCase().includes('lab') || 
            m.name?.toLowerCase().includes('exercise') ||
            m.name?.toLowerCase().includes('practical')
        );
        const regularMaterials = materials.filter(m => 
            !m.name?.toLowerCase().includes('lab') && 
            !m.name?.toLowerCase().includes('exercise') &&
            !m.name?.toLowerCase().includes('practical')
        );

        return (
            <div className="space-y-6">
                {!activeLab ? (
                    <>
                        {/* Mode Selection */}
                        <div className="duo-card">
                            <h4 className="font-bold text-primary mb-3 flex items-center gap-2">
                                <FlaskConical className="text-[#9333ea]" size={20} />
                                Lab Mode
                            </h4>
                            <div className="grid grid-cols-2 gap-3 mb-4">
                                <button
                                    onClick={() => setLabMode("solve")}
                                    className={`p-4 rounded-xl border-2 transition-all text-left ${
                                        labMode === "solve" 
                                            ? 'border-[#9333ea] bg-[#9333ea]/10' 
                                            : 'border-gray-200 dark:border-gray-700 hover:border-[#9333ea]'
                                    }`}
                                >
                                    <BookOpen size={24} className={labMode === "solve" ? "text-[#9333ea]" : "text-muted"} />
                                    <h5 className="font-bold text-primary mt-2">Solve Lab</h5>
                                    <p className="text-xs text-secondary">Work on a lab uploaded by your teacher</p>
                                </button>
                                <button
                                    onClick={() => setLabMode("create")}
                                    className={`p-4 rounded-xl border-2 transition-all text-left ${
                                        labMode === "create" 
                                            ? 'border-[#58cc02] bg-[#58cc02]/10' 
                                            : 'border-gray-200 dark:border-gray-700 hover:border-[#58cc02]'
                                    }`}
                                >
                                    <Sparkles size={24} className={labMode === "create" ? "text-[#58cc02]" : "text-muted"} />
                                    <h5 className="font-bold text-primary mt-2">Create Lab</h5>
                                    <p className="text-xs text-secondary">Generate a new lab from course content</p>
                                </button>
                            </div>

                            {/* Solve Mode - Lab Materials Selector */}
                            {labMode === "solve" && (
                                <div className="space-y-3">
                                    <h5 className="font-bold text-sm text-primary flex items-center gap-2">
                                        <FileText size={16} className="text-[#9333ea]" />
                                        Select Lab Document (uploaded by teacher)
                                    </h5>
                                    {labMaterials.length > 0 ? (
                                        <div className="grid gap-2 max-h-48 overflow-y-auto">
                                            {labMaterials.map((m) => (
                                                <label key={m.id} className="flex items-center gap-3 p-3 rounded-xl border-2 border-gray-200 dark:border-gray-700 hover:border-[#9333ea] cursor-pointer transition-colors">
                                                    <input
                                                        type="checkbox"
                                                        checked={selectedLabMaterials.includes(m.id)}
                                                        onChange={(e) => {
                                                            if (e.target.checked) {
                                                                setSelectedLabMaterials([...selectedLabMaterials, m.id]);
                                                            } else {
                                                                setSelectedLabMaterials(selectedLabMaterials.filter(id => id !== m.id));
                                                            }
                                                        }}
                                                        className="w-5 h-5 rounded border-gray-300 text-[#9333ea] focus:ring-[#9333ea]"
                                                    />
                                                    <div className="flex-1 min-w-0">
                                                        <p className="font-medium text-primary text-sm truncate">{m.name}</p>
                                                        <p className="text-xs text-muted">Lab/Exercise</p>
                                                    </div>
                                                </label>
                                            ))}
                                        </div>
                                    ) : (
                                        <div className="text-center p-4 bg-gray-50 dark:bg-gray-800 rounded-xl">
                                            <p className="text-muted text-sm">No lab documents found.</p>
                                            <p className="text-xs text-muted mt-1">Ask your teacher to upload lab exercises (files with "lab", "exercise", or "practical" in the name)</p>
                                        </div>
                                    )}
                                    <button
                                        onClick={() => handleGenerateLabWithMode("solve")}
                                        disabled={aiLoading || selectedLabMaterials.length === 0}
                                        className="btn-duo btn-duo-green w-full disabled:opacity-50"
                                    >
                                        {aiLoading ? (
                                            <span className="flex items-center justify-center gap-2">
                                                <Loader2 className="animate-spin" size={20} /> Loading Lab...
                                            </span>
                                        ) : (
                                            <span className="flex items-center justify-center gap-2">
                                                <Play size={20} /> Start Lab
                                            </span>
                                        )}
                                    </button>
                                </div>
                            )}

                            {/* Create Mode - Regular Materials Selector */}
                            {labMode === "create" && (
                                <div className="space-y-3">
                                    <h5 className="font-bold text-sm text-primary flex items-center gap-2">
                                        <FileText size={16} className="text-[#58cc02]" />
                                        Select Course Content to Base Lab On
                                    </h5>
                                    {regularMaterials.length > 0 ? (
                                        <div className="grid gap-2 max-h-48 overflow-y-auto">
                                            {regularMaterials.map((m) => (
                                                <label key={m.id} className="flex items-center gap-3 p-3 rounded-xl border-2 border-gray-200 dark:border-gray-700 hover:border-[#58cc02] cursor-pointer transition-colors">
                                                    <input
                                                        type="checkbox"
                                                        checked={selectedMaterials.includes(m.id)}
                                                        onChange={(e) => {
                                                            if (e.target.checked) {
                                                                setSelectedMaterials([...selectedMaterials, m.id]);
                                                            } else {
                                                                setSelectedMaterials(selectedMaterials.filter(id => id !== m.id));
                                                            }
                                                        }}
                                                        className="w-5 h-5 rounded border-gray-300 text-[#58cc02] focus:ring-[#58cc02]"
                                                    />
                                                    <div className="flex-1 min-w-0">
                                                        <p className="font-medium text-primary text-sm truncate">{m.name}</p>
                                                    </div>
                                                </label>
                                            ))}
                                        </div>
                                    ) : (
                                        <p className="text-muted text-sm text-center p-4">No course materials found.</p>
                                    )}
                                    <button
                                        onClick={() => handleGenerateLabWithMode("create")}
                                        disabled={aiLoading}
                                        className="btn-duo btn-duo-green w-full"
                                    >
                                        {aiLoading ? (
                                            <span className="flex items-center justify-center gap-2">
                                                <Loader2 className="animate-spin" size={20} /> Generating...
                                            </span>
                                        ) : (
                                            <span className="flex items-center justify-center gap-2">
                                                <Sparkles size={20} /> Generate New Lab
                                            </span>
                                        )}
                                    </button>
                                </div>
                            )}
                        </div>

                        {/* Existing Labs */}
                        {labs.length > 0 && (
                            <div className="space-y-3">
                                <h4 className="font-bold text-primary">Your Labs</h4>
                                {labs.map((lab) => (
                                    <button
                                        key={lab.id}
                                        onClick={() => { setActiveLab(lab); setLabCode(lab.steps?.[0]?.starter_code || ""); }}
                                        className="duo-card duo-card-interactive w-full text-left"
                                    >
                                        <div className="flex items-center justify-between">
                                            <div>
                                                <div className="flex items-center gap-2 mb-1">
                                                    <h5 className="font-bold text-primary">{lab.title}</h5>
                                                    {lab.is_from_uploaded_lab && (
                                                        <span className="text-xs px-2 py-0.5 bg-[#9333ea]/20 text-[#9333ea] rounded-full font-bold">
                                                            Teacher Lab
                                                        </span>
                                                    )}
                                                </div>
                                                <p className="text-sm text-secondary">{lab.description}</p>
                                                <div className="flex items-center gap-3 mt-2 text-xs">
                                                    <span className={`px-2 py-1 rounded-full font-bold ${
                                                        lab.difficulty === "beginner" ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400" :
                                                        lab.difficulty === "intermediate" ? "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400" :
                                                        "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                                                    }`}>
                                                        {lab.difficulty}
                                                    </span>
                                                    <span className="flex items-center gap-1 text-muted">
                                                        <Clock size={14} /> {lab.estimated_time_minutes} min
                                                    </span>
                                                </div>
                                            </div>
                                            <ChevronRight size={20} className="text-[#1cb0f6]" />
                                        </div>
                                    </button>
                                ))}
                            </div>
                        )}
                    </>
                ) : (
                <div className="space-y-4">
                    <button onClick={() => setActiveLab(null)} className="flex items-center gap-2 text-secondary hover:text-primary transition-colors">
                        <ArrowLeft size={18} /> Back to Labs
                    </button>
                    
                    <div className="duo-card">
                        <h3 className="text-xl font-black text-primary mb-2">{activeLab.title}</h3>
                        <p className="text-secondary mb-4">{activeLab.description}</p>
                        
                        <div className="mb-4 p-4 bg-[#58cc02]/10 rounded-xl border-l-4 border-[#58cc02]">
                            <h4 className="font-bold text-primary mb-2 flex items-center gap-2">
                                <Target className="text-[#58cc02]" size={16} />
                                Learning Objectives
                            </h4>
                            <ul className="space-y-2">
                                {activeLab.learning_objectives.map((obj: string, i: number) => (
                                    <li key={i} className="flex items-start gap-2 text-sm text-secondary">
                                        <Check size={14} className="text-[#58cc02] mt-0.5 shrink-0" />
                                        {obj}
                                    </li>
                                ))}
                            </ul>
                        </div>
                        
                        {activeLab.steps?.[0] && (
                            <div className="mb-4">
                                <h4 className="font-bold text-primary mb-2 flex items-center gap-2">
                                    <BookOpen className="text-[#1cb0f6]" size={16} />
                                    Instructions - {activeLab.steps[0].title}
                                </h4>
                                <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl">
                                    {renderFormattedContent(activeLab.steps[0].instructions)}
                                </div>
                            </div>
                        )}
                    </div>

                    <div className="duo-card">
                        <h4 className="font-bold text-primary mb-2 flex items-center gap-2">
                            <FileText size={16} className="text-[#9333ea]" />
                            Your Code
                        </h4>
                        <textarea
                            value={labCode}
                            onChange={(e) => setLabCode(e.target.value)}
                            className="w-full h-64 p-4 font-mono text-sm bg-gray-900 text-green-400 rounded-xl border-2 border-gray-700 focus:border-[#58cc02] outline-none transition-colors"
                            placeholder="Write your code here..."
                        />
                        <div className="flex gap-3 mt-3">
                            <button
                                onClick={handleSubmitLab}
                                disabled={aiLoading || !labCode.trim()}
                                className="btn-duo btn-duo-green flex-1 disabled:opacity-50"
                            >
                                {aiLoading ? <Loader2 className="animate-spin" size={20} /> : (
                                    <span className="flex items-center justify-center gap-2">
                                        <Play size={18} /> Submit Solution
                                    </span>
                                )}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
        );
    };

    // Mock Exam Render
    const renderMockExam = () => (
        <div className="space-y-6">
            {!activeExam ? (
                <>
                    {/* Generate New Exam */}
                    <div className="duo-card">
                        <h4 className="font-bold text-primary mb-3 flex items-center gap-2">
                            <GraduationCap className="text-[#1cb0f6]" size={20} />
                            Create Mock Exam
                        </h4>
                        {materials.length > 0 && renderMaterialSelector()}
                        <button
                            onClick={handleGenerateMockExam}
                            disabled={aiLoading}
                            className="btn-duo btn-duo-green w-full mt-3"
                        >
                            {aiLoading ? (
                                <span className="flex items-center justify-center gap-2">
                                    <Loader2 className="animate-spin" size={20} /> Generating Exam...
                                </span>
                            ) : (
                                <span className="flex items-center justify-center gap-2">
                                    <Sparkles size={20} /> Generate 30-Question Exam (60 min)
                                </span>
                            )}
                        </button>
                    </div>

                    {/* Existing Exams */}
                    {mockExams.length > 0 && (
                        <div className="space-y-3">
                            <h4 className="font-bold text-primary">Available Exams</h4>
                            {mockExams.map((exam) => (
                                <div key={exam.id} className="duo-card hover:border-[#1cb0f6] transition-colors">
                                    <div className="flex items-center justify-between">
                                        <div>
                                            <h5 className="font-bold text-primary">{exam.title}</h5>
                                            <div className="flex items-center gap-3 mt-2 text-sm text-secondary">
                                                <span className="flex items-center gap-1">
                                                    <ClipboardList size={14} /> {exam.questions.length} questions
                                                </span>
                                                <span className="flex items-center gap-1">
                                                    <Clock size={14} /> {exam.duration_minutes} min
                                                </span>
                                                {exam.based_on_past_exam && (
                                                    <span className="px-2 py-0.5 bg-[#ff9600]/20 text-[#ff9600] rounded-full text-xs font-bold">
                                                        Based on Past Exam
                                                    </span>
                                                )}
                                            </div>
                                        </div>
                                        <button
                                            onClick={() => handleStartExam(exam)}
                                            className="btn-duo btn-duo-green"
                                        >
                                            <Play size={18} className="mr-1" /> Start
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </>
            ) : (
                // Written Exam - All Questions Displayed
                <div className="space-y-6">
                    {/* Exam Header */}
                    <div className="duo-card bg-linear-to-r from-[#1cb0f6]/10 to-transparent border-l-4 border-[#1cb0f6]">
                        <div className="flex items-center justify-between mb-3">
                            <h3 className="text-xl font-black text-primary">{activeExam.title}</h3>
                            <button onClick={handleCloseExam} className="text-secondary hover:text-primary">
                                <XCircle size={24} />
                            </button>
                        </div>
                        <p className="text-secondary mb-3">{activeExam.description}</p>
                        <div className="flex flex-wrap gap-3 text-sm">
                            <span className="flex items-center gap-1 text-muted">
                                <Clock size={14} /> {activeExam.duration_minutes} minutes
                            </span>
                            <span className="flex items-center gap-1 text-muted">
                                <Target size={14} /> {activeExam.total_points} points total
                            </span>
                            <span className="flex items-center gap-1 text-muted">
                                <GraduationCap size={14} /> Pass: {activeExam.passing_score} points
                            </span>
                        </div>
                    </div>

                    {/* Instructions */}
                    <div className="duo-card bg-[#ff9600]/10 border-l-4 border-[#ff9600]">
                        <h4 className="font-bold text-primary mb-2 flex items-center gap-2">
                            <BookOpen className="text-[#ff9600]" size={18} />
                            Instructions
                        </h4>
                        <div className="text-secondary text-sm whitespace-pre-line">
                            {activeExam.instructions}
                        </div>
                    </div>

                    {/* All Questions */}
                    <div className="space-y-6">
                        {examQuestions.map((question, index) => (
                            <div key={question.id} className="duo-card">
                                <div className="flex items-start gap-4">
                                    <div className="w-10 h-10 rounded-full bg-[#1cb0f6] text-white flex items-center justify-center font-black shrink-0">
                                        {question.question_number}
                                    </div>
                                    <div className="flex-1">
                                        <div className="flex items-center justify-between mb-2">
                                            <span className="text-xs font-bold text-[#58cc02] px-2 py-1 bg-[#58cc02]/10 rounded-full">
                                                {question.points} points
                                            </span>
                                            <span className="text-xs text-muted capitalize">
                                                {question.type.replace('_', ' ')}
                                            </span>
                                        </div>
                                        <p className="text-primary font-medium mb-3 leading-relaxed">
                                            {renderFormattedContent(question.question)}
                                        </p>
                                        
                                        {/* Sub-questions if any */}
                                        {question.sub_questions && question.sub_questions.length > 0 && (
                                            <div className="ml-4 space-y-3 border-l-2 border-gray-200 dark:border-gray-700 pl-4">
                                                {question.sub_questions.map((sub, subIdx) => (
                                                    <div key={subIdx}>
                                                        <span className="font-bold text-[#1cb0f6]">({sub.part})</span>{' '}
                                                        <span className="text-secondary">{sub.question}</span>
                                                        <span className="text-xs text-muted ml-2">[{sub.points} marks]</span>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                        
                                        {/* Answer space indicator */}
                                        {!showExamAnswers && (
                                            <div className="mt-4 p-4 border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl">
                                                <p className="text-muted text-sm text-center">
                                                    ✍️ Write your answer on your answer sheet
                                                </p>
                                            </div>
                                        )}
                                        
                                        {/* Model Answer - shown when revealed */}
                                        {showExamAnswers && (
                                            <div className="mt-4 p-4 bg-[#58cc02]/10 border-l-4 border-[#58cc02] rounded-r-xl">
                                                <h5 className="font-bold text-[#58cc02] mb-2 flex items-center gap-2">
                                                    <CheckCircle size={16} />
                                                    Model Answer
                                                </h5>
                                                <div className="text-secondary">
                                                    {renderFormattedContent(question.answer)}
                                                </div>
                                                {question.marking_scheme && (
                                                    <div className="mt-3 pt-3 border-t border-[#58cc02]/20">
                                                        <span className="text-xs font-bold text-[#58cc02]">Marking Scheme: </span>
                                                        <span className="text-xs text-muted">{question.marking_scheme}</span>
                                                    </div>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Reveal Answers Button */}
                    <div className="sticky bottom-4 flex gap-3">
                        {!showExamAnswers ? (
                            <button 
                                onClick={handleRevealExamAnswers}
                                className="btn-duo btn-duo-green flex-1 shadow-lg"
                            >
                                <CheckCircle size={18} className="mr-2" />
                                I'm Done - Reveal Answers
                            </button>
                        ) : (
                            <button 
                                onClick={handleCloseExam}
                                className="btn-duo btn-duo-outline flex-1"
                            >
                                <RotateCcw size={18} className="mr-2" />
                                Back to Exams
                            </button>
                        )}
                    </div>
                </div>
            )}
        </div>
    );

    const renderToolContent = () => {
        switch (activeTool) {
            case "learning-path":
                return renderLearningPath();
            case "deep-dive":
                return renderDeepDive();
            case "flashcards":
                return renderFlashcards();
            case "quiz":
                return renderQuiz();
            case "labs":
                return renderLabs();
            case "mock-exam":
                return renderMockExam();
            case "summary":
                return renderSummary();
            case "notes":
                return renderNotes();
            case "chat":
                return renderChat();
            default:
                return null;
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center py-20">
                <div className="duo-loader"></div>
            </div>
        );
    }

    const colorMap: Record<string, string> = {
        "duo-blue": "#1cb0f6",
        "duo-green": "#58cc02",
        "duo-orange": "#ff9600",
        "duo-purple": "#ce82ff",
        "duo-red": "#ff4b4b"
    };

    return (
        <div className="space-y-6">
            <div className="duo-card bg-gradient-to-br from-[#58cc02] to-[#1cb0f6] border-0 text-white p-8">
                <button onClick={() => router.back()} className="flex items-center gap-2 text-white/80 hover:text-white mb-4">
                    <ArrowLeft size={20} /> Back
                </button>
                <h1 className="text-3xl font-black mb-2">{course?.name || "Course"}</h1>
                <p className="text-white/80">{course?.description || "AI-powered learning tools at your fingertips"}</p>
                <div className="mt-4 flex gap-3">
                    <span className="px-4 py-2 rounded-xl bg-white/20 font-bold text-sm">
                        {materials.length} Materials
                    </span>
                    <span className="px-4 py-2 rounded-xl bg-white/20 font-bold text-sm">
                        RAG Enabled
                    </span>
                </div>
            </div>

            {!activeTool && (
                <>
                    <h2 className="text-xl font-black text-primary flex items-center gap-2">
                        <Zap className="text-[#ff9600]" size={24} />
                        AI Learning Tools
                    </h2>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                        {aiTools.map((tool) => {
                            const Icon = tool.icon;
                            const bgColor = colorMap[tool.color] || "#1cb0f6";
                            return (
                                <button
                                    key={tool.id}
                                    onClick={() => handleToolSelect(tool.id)}
                                    className="duo-card duo-card-interactive text-left group"
                                >
                                    <div 
                                        className="w-12 h-12 rounded-xl flex items-center justify-center text-white mb-3"
                                        style={{ background: `linear-gradient(135deg, ${bgColor}, ${bgColor}dd)` }}
                                    >
                                        <Icon size={24} />
                                    </div>
                                    <h3 className="font-bold text-primary">{tool.name}</h3>
                                    <p className="text-sm text-secondary mt-1">{tool.description}</p>
                                    <div className="flex items-center gap-1 text-sm font-bold text-[#1cb0f6] mt-3 group-hover:gap-2 transition-all">
                                        Open <ChevronRight size={16} />
                                    </div>
                                </button>
                            );
                        })}
                    </div>

                    <h2 className="text-xl font-black text-primary">Course Materials</h2>
                    <div className="duo-card">
                        {materials.length === 0 ? (
                            <p className="text-center text-muted py-8">No materials uploaded yet</p>
                        ) : (
                            <div className="space-y-2">
                                {materials.map((m) => (
                                    <div key={m.id} className="flex items-center justify-between p-3 rounded-xl bg-secondary hover:bg-tertiary transition-colors">
                                        <div className="flex items-center gap-3">
                                            <FileText className="text-[#1cb0f6]" size={20} />
                                            <div>
                                                <p className="font-bold text-primary">{m.title}</p>
                                                <p className="text-xs text-muted">{m.material_type}</p>
                                            </div>
                                        </div>
                                        <a
                                            href={`http://localhost:8000${m.file_url}`}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="text-sm font-bold text-[#1cb0f6] hover:underline"
                                        >
                                            View
                                        </a>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </>
            )}

            {activeTool && (
                <div className="space-y-4">
                    <button onClick={closeTool} className="flex items-center gap-2 text-secondary hover:text-primary font-bold">
                        <ArrowLeft size={20} /> Back to Tools
                    </button>
                    
                    <div className="duo-card">
                        <div className="flex items-center gap-3 mb-6">
                            {(() => {
                                const tool = aiTools.find(t => t.id === activeTool);
                                if (!tool) return null;
                                const Icon = tool.icon;
                                return (
                                    <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#58cc02] to-[#1cb0f6] flex items-center justify-center text-white">
                                        <Icon size={20} />
                                    </div>
                                );
                            })()}
                            <h2 className="text-xl font-black text-primary">
                                {aiTools.find(t => t.id === activeTool)?.name}
                            </h2>
                        </div>
                        {renderToolContent()}
                    </div>
                </div>
            )}
        </div>
    );
}
