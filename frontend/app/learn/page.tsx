"use client";

import { BookOpen, ChevronRight, Lock, Star } from "lucide-react";
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { API } from "@/lib/api";

export default function StudentLearnPage() {
    const router = useRouter();
    const [courses, setCourses] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    
    const [studentId, setStudentId] = useState<string>("");
    const [studentCourseIds, setStudentCourseIds] = useState<string[]>([]);

    useEffect(() => {
        // Check if user is a student
        const userStr = localStorage.getItem("user");
        if (userStr) {
            try {
                const user = JSON.parse(userStr);
                if (user.role !== "student") {
                    router.push(`/${user.role === 'admin' ? 'admin' : user.role === 'responsible' ? 'responsible' : user.role === 'teacher' ? 'teacher' : 'login'}`);
                    return;
                }
                setStudentId(user.id || user._id || "");
                setStudentCourseIds(user.course_ids || []);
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
    }, [router]);

    const fetchCourses = async () => {
        try {
            const allCourses = await API.getCourses();
            setCourses(allCourses || []);
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const enrolledCourses = courses.filter(course => 
        studentCourseIds.includes(course.id || course._id)
    );

    return (
        <div className="min-h-screen pb-24 lg:pb-8">
            <div className="max-w-5xl mx-auto space-y-8">
                {/* Header */}
                <div className="text-center space-y-2">
                    <h1 className="text-4xl font-black text-primary">My Learning Path</h1>
                    <p className="text-lg text-secondary">Choose a course to continue your journey</p>
                </div>

                {loading && (
                    <div className="text-center py-20">
                        <div className="duo-loader mx-auto"></div>
                        <p className="mt-4 text-secondary font-bold">Loading your courses...</p>
                    </div>
                )}

                {!loading && enrolledCourses.length === 0 && (
                    <div className="duo-card p-16 text-center">
                        <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-secondary flex items-center justify-center">
                            <Lock size={40} className="text-muted" />
                        </div>
                        <h3 className="text-2xl font-black text-primary mb-3">No courses yet!</h3>
                        <p className="text-secondary text-lg">Contact your administrator to unlock courses and start learning</p>
                    </div>
                )}

                {!loading && enrolledCourses.length > 0 && (
                    <div className="space-y-6">
                        {enrolledCourses.map((course, index) => {
                            const progress = Math.floor(Math.random() * 100); // Mock progress
                            const isCompleted = progress === 100;
                            const stars = Math.floor(Math.random() * 3) + 1; // Mock stars earned
                            
                            return (
                                <div
                                    key={course.id}
                                    onClick={() => router.push(`/courses/${course.id}`)}
                                    className="duo-course-card group"
                                >
                                    <div className="flex items-center gap-6">
                                        {/* Course Icon */}
                                        <div className={`
                                            duo-course-icon shrink-0 w-20 h-20 group-hover:scale-110 transition-transform
                                            ${isCompleted 
                                                ? 'bg-gradient-to-br from-yellow-400 to-orange-500' 
                                                : 'bg-gradient-to-br from-[#58cc02] to-[#1cb0f6]'}
                                        `}>
                                            {isCompleted ? (
                                                <Star className="fill-current" size={40} />
                                            ) : (
                                                <BookOpen size={36} />
                                            )}
                                        </div>
                                        
                                        {/* Course Info */}
                                        <div className="flex-1 min-w-0">
                                            <div className="flex items-start justify-between mb-2">
                                                <div>
                                                    <h3 className="text-2xl font-black text-primary group-hover:text-duo-green transition-colors">
                                                        {course.name}
                                                    </h3>
                                                    <p className="text-sm text-secondary font-bold">
                                                        {course.code} · {course.credits} Credits
                                                    </p>
                                                </div>
                                                <ChevronRight className="text-muted group-hover:text-duo-green group-hover:translate-x-1 transition-all" size={28} />
                                            </div>
                                            
                                            {/* Progress Bar */}
                                            <div className="mb-3">
                                                <div className="flex items-center justify-between mb-1">
                                                    <span className="text-xs font-bold text-secondary">Progress</span>
                                                    <span className="text-xs font-bold text-duo-green">{progress}%</span>
                                                </div>
                                                <div className="duo-progress h-3">
                                                    <div 
                                                        className="duo-progress-fill"
                                                        style={{ width: `${progress}%` }}
                                                    />
                                                </div>
                                            </div>
                                            
                                            {/* Stats */}
                                            <div className="flex items-center gap-4">
                                                {isCompleted && (
                                                    <div className="flex items-center gap-1">
                                                        {[...Array(stars)].map((_, i) => (
                                                            <Star key={i} className="fill-yellow-400 text-yellow-400" size={16} />
                                                        ))}
                                                        <span className="ml-1 text-xs font-bold text-secondary">{stars} stars earned</span>
                                                    </div>
                                                )}
                                                {!isCompleted && (
                                                    <span className="duo-badge duo-badge-blue">
                                                        Continue Learning
                                                    </span>
                                                )}
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                )}
            </div>
        </div>
    );
}
