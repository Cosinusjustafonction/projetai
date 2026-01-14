"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { BookOpen, FileText, FlaskConical, PenTool, Upload, Trash2, X, Loader2, CheckCircle } from "lucide-react";
import { API } from "@/lib/api";

export default function TeacherDashboard() {
    const router = useRouter();
    const [selectedCourse, setSelectedCourse] = useState<string | null>(null);
    const [activeTab, setActiveTab] = useState("resource");
    const [courses, setCourses] = useState<any[]>([]);
    const [materials, setMaterials] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [showUploadModal, setShowUploadModal] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [uploadSuccess, setUploadSuccess] = useState(false);
    
    // Get teacher ID from localStorage
    const [teacherId, setTeacherId] = useState<string>("");
    
    // Upload form state
    const [uploadForm, setUploadForm] = useState({
        title: "",
        description: "",
    });
    const [selectedFile, setSelectedFile] = useState<File | null>(null);

    useEffect(() => {
        // Check if user is a teacher
        const userStr = localStorage.getItem("user");
        if (userStr) {
            try {
                const user = JSON.parse(userStr);
                if (user.role !== "teacher") {
                    // Redirect to appropriate dashboard
                    router.push(`/${user.role === 'admin' ? 'admin' : user.role === 'responsible' ? 'responsible' : 'learn'}`);
                    return;
                }
                setTeacherId(user.id || user._id || "");
            } catch (e) {
                console.error("Failed to parse user", e);
                router.push('/login');
                return;
            }
        } else {
            router.push('/login');
            return;
        }
        fetchCourses();
    }, []);

    useEffect(() => {
        if (selectedCourse) {
            fetchMaterials();
        }
    }, [selectedCourse, activeTab]);

    const fetchCourses = async () => {
        try {
            const data = await API.getCourses();
            setCourses(data || []);
        } catch (e) {
            console.error(e);
        }
    };

    const fetchMaterials = async () => {
        if (!selectedCourse) return;
        setLoading(true);
        try {
            const data = await API.getMaterialsByCourse(selectedCourse);
            console.log("Fetched materials:", data);
            console.log("Active tab (filter):", activeTab);
            // Filter by material type based on active tab
            const filtered = data.filter((m: any) => m.material_type === activeTab);
            console.log("Filtered materials:", filtered);
            setMaterials(filtered || []);
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const handleUpload = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!selectedCourse || !selectedFile) {
            alert("Please select a file to upload");
            return;
        }
        
        if (!teacherId) {
            alert("Teacher ID not found. Please log in again.");
            return;
        }
        
        setUploading(true);
        setUploadSuccess(false);
        
        try {
            const formData = new FormData();
            formData.append("file", selectedFile);
            formData.append("course_id", selectedCourse);
            formData.append("teacher_id", teacherId);
            formData.append("title", uploadForm.title);
            formData.append("description", uploadForm.description || "");
            formData.append("material_type", activeTab);
            
            console.log("Uploading with material_type:", activeTab);
            const result = await API.uploadMaterial(formData);
            console.log("Upload result:", result);
            
            // Show success message
            setUploadSuccess(true);
            
            // Reset form and refresh materials list
            setUploadForm({ title: "", description: "" });
            setSelectedFile(null);
            
            // Refresh materials immediately
            await fetchMaterials();
            
            // Wait a moment to show success, then close modal
            setTimeout(() => {
                setShowUploadModal(false);
                setUploadSuccess(false);
            }, 1000);
            
        } catch (e: any) {
            console.error("Upload error:", e);
            alert(`Failed to upload material: ${e.message || "Unknown error"}`);
        } finally {
            setUploading(false);
        }
    };

    const handleDelete = async (id: string) => {
        if (!confirm("Delete this material?")) return;
        try {
            await API.deleteMaterial(id);
            fetchMaterials();
        } catch (e) {
            alert("Failed to delete material");
        }
    };

    const currentCourse = courses.find(c => c.id === selectedCourse);

    if (!selectedCourse) {
        return (
            <div className="space-y-6">
                <h1 className="text-3xl font-black text-primary">Teacher Dashboard</h1>
                <p className="text-secondary">Select a course to manage content.</p>

                <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {courses.map(course => (
                        <button
                            key={course.id}
                            onClick={() => setSelectedCourse(course.id)}
                            className="duo-card duo-card-interactive group flex flex-col items-center justify-center gap-4 p-8 text-center"
                        >
                            <div className="rounded-2xl bg-[#1cb0f6]/10 p-4 text-[#1cb0f6] group-hover:bg-[#1cb0f6] group-hover:text-white transition-colors">
                                <BookOpen size={48} />
                            </div>
                            <div>
                                <h3 className="text-xl font-black text-primary">{course.name}</h3>
                                <p className="text-sm font-bold text-muted uppercase">
                                    {course.credits || 0} Credits
                                </p>
                            </div>
                        </button>
                    ))}
                </div>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center gap-4">
                <button onClick={() => setSelectedCourse(null)} className="text-sm font-bold text-secondary hover:text-primary uppercase transition-colors">
                    &larr; Back to Courses
                </button>
                <div className="h-6 w-px bg-default"></div>
                <h1 className="text-2xl font-black text-primary">{currentCourse?.name || "Course"}</h1>
            </div>

            <div className="duo-card">
                {/* Tabs */}
                <div className="mb-8 flex gap-2 overflow-x-auto pb-2">
                    {[
                        { id: "resource", label: "Resources", icon: BookOpen },
                        { id: "lab", label: "Labs", icon: FlaskConical },
                        { id: "exercise", label: "Exercises", icon: PenTool },
                        { id: "exam", label: "Past Exams", icon: FileText },
                    ].map(tab => (
                        <button
                            key={tab.id}
                            onClick={() => setActiveTab(tab.id)}
                            className={`flex items-center gap-2 rounded-xl px-4 py-3 text-sm font-bold uppercase whitespace-nowrap transition-colors border-2 ${activeTab === tab.id
                                    ? "bg-[#1cb0f6]/10 border-[#1cb0f6]/30 text-[#1cb0f6]"
                                    : "border-transparent text-secondary hover:bg-hover hover:text-primary"
                                }`}
                        >
                            <tab.icon size={18} />
                            {tab.label}
                        </button>
                    ))}
                </div>

                {/* Content Area */}
                <div className="space-y-6">
                    <div className="flex items-center justify-between rounded-xl bg-secondary p-6 border-2 border-dashed border-default">
                        <div className="flex items-center gap-4">
                            <div className="rounded-full bg-tertiary p-3 text-secondary">
                                <Upload size={24} />
                            </div>
                            <div>
                                <h3 className="font-bold text-primary">Upload {activeTab}</h3>
                                <p className="text-sm text-muted">Add new materials for students</p>
                            </div>
                        </div>
                        <button 
                            onClick={() => setShowUploadModal(true)}
                            className="btn-duo btn-duo-blue"
                        >
                            Upload File
                        </button>
                    </div>

                    <h3 className="font-bold text-muted uppercase text-sm mt-8">Uploaded Content</h3>
                    
                    {loading && (
                        <div className="flex items-center justify-center py-12 text-secondary">
                            <Loader2 size={32} className="animate-spin mr-2" />
                            <span>Loading materials...</span>
                        </div>
                    )}
                    
                    {!loading && materials.length === 0 && (
                        <div className="text-center py-12 text-muted">
                            No items uploaded yet.
                        </div>
                    )}
                    
                    {!loading && materials.length > 0 && (
                        <div className="grid grid-cols-1 gap-3">
                            {materials.map((material) => (
                                <div key={material.id} className="flex items-center justify-between rounded-xl border-2 border-default p-4 hover:bg-hover transition-colors">
                                    <div>
                                        <h4 className="font-bold text-primary">{material.title}</h4>
                                        <p className="text-sm text-secondary">{material.description || "No description"}</p>
                                        {material.file_name && (
                                            <p className="text-xs text-secondary font-medium mt-1">📎 {material.file_name}</p>
                                        )}
                                        <a 
                                            href={`http://localhost:8000${material.file_url}`} 
                                            target="_blank" 
                                            rel="noopener noreferrer"
                                            className="text-xs text-duo-blue hover:underline mt-1 inline-block"
                                        >
                                            Download File
                                        </a>
                                    </div>
                                    <button 
                                        onClick={() => handleDelete(material.id)}
                                        className="text-[#ff4b4b] hover:text-[#ea2b2b] transition-colors"
                                    >
                                        <Trash2 size={18} />
                                    </button>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            {/* Upload Modal */}
            {showUploadModal && (
                <div className="duo-modal-overlay">
                    <div className="duo-modal">
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="text-xl font-black text-primary">Upload {activeTab}</h3>
                            <button onClick={() => setShowUploadModal(false)} className="text-muted hover:text-primary transition-colors">
                                <X size={24} />
                            </button>
                        </div>
                        <form onSubmit={handleUpload} className="space-y-4">
                            <div>
                                <label className="mb-2 block text-sm font-bold text-secondary">Title</label>
                                <input
                                    required
                                    className="duo-input"
                                    value={uploadForm.title}
                                    onChange={(e) => setUploadForm({...uploadForm, title: e.target.value})}
                                />
                            </div>
                            <div>
                                <label className="mb-2 block text-sm font-bold text-secondary">Description</label>
                                <textarea
                                    className="duo-input"
                                    rows={3}
                                    value={uploadForm.description}
                                    onChange={(e) => setUploadForm({...uploadForm, description: e.target.value})}
                                />
                            </div>
                            <div>
                                <label className="mb-2 block text-sm font-bold text-secondary">Upload File</label>
                                <div className="flex flex-col gap-2">
                                    <input
                                        type="file"
                                        required
                                        accept=".pdf,.doc,.docx,.ppt,.pptx,.txt,.zip"
                                        onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                                        className="duo-input file:mr-4 file:rounded-lg file:border-0 file:bg-[#1cb0f6]/10 file:px-4 file:py-2 file:text-sm file:font-bold file:text-[#1cb0f6] hover:file:bg-[#1cb0f6]/20"
                                    />
                                    {selectedFile && (
                                        <div className="flex items-center gap-2 rounded-lg bg-[#58cc02]/10 p-2 text-sm text-[#58cc02]">
                                            <FileText size={16} />
                                            <span className="font-medium">{selectedFile.name}</span>
                                            <span className="text-xs">({(selectedFile.size / 1024).toFixed(2)} KB)</span>
                                        </div>
                                    )}
                                </div>
                            </div>
                            
                            {/* Success Message */}
                            {uploadSuccess && (
                                <div className="flex items-center gap-2 rounded-xl bg-[#58cc02]/10 p-3 text-[#58cc02]">
                                    <CheckCircle size={20} />
                                    <span className="font-bold">Upload successful!</span>
                                </div>
                            )}
                            
                            <button 
                                type="submit" 
                                disabled={uploading || uploadSuccess}
                                className="btn-duo btn-duo-green w-full disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                            >
                                {uploading && <Loader2 size={20} className="animate-spin" />}
                                {uploading ? "Uploading..." : uploadSuccess ? "Uploaded!" : "Upload Material"}
                            </button>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
