"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { API } from "@/lib/api";
import { BookOpen, Calendar, GraduationCap, Users, Plus, Trash2, Edit, X, Save } from "lucide-react";

export default function ResponsibleDashboard() {
    const searchParams = useSearchParams();
    const [activeTab, setActiveTab] = useState("majors");

    const [majors, setMajors] = useState<any[]>([]);
    const [years, setYears] = useState<any[]>([]);
    const [courses, setCourses] = useState<any[]>([]);
    const [teachers, setTeachers] = useState<any[]>([]);
    const [students, setStudents] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);

    // Modals
    const [showAddModal, setShowAddModal] = useState(false);
    const [showEditModal, setShowEditModal] = useState(false);
    const [selectedItem, setSelectedItem] = useState<any>(null);

    // Form State
    const [formData, setFormData] = useState<any>({});

    // Sync tab with URL
    useEffect(() => {
        const tab = searchParams.get("tab") || "majors";
        setActiveTab(tab);
        // Reset view state when tab changes
        setShowAddModal(false);
        setShowEditModal(false);
        setSelectedItem(null);
    }, [searchParams]);

    const fetchData = async () => {
        setLoading(true);
        try {
            if (activeTab === "majors") {
                const data = await API.getMajors();
                setMajors(data || []);
            } else if (activeTab === "levels") {
                // Also fetch majors for the dropdown
                const [levelsData, majorsData] = await Promise.all([
                    API.getYears(),
                    API.getMajors()
                ]);
                setYears(levelsData || []);
                setMajors(majorsData || []);
            } else if (activeTab === "courses") {
                // Also fetch years and teachers for dropdowns
                const [coursesData, yearsData, teachersData] = await Promise.all([
                    API.getCourses(),
                    API.getYears(),
                    API.getUsersByRole("teacher")
                ]);
                setCourses(coursesData || []);
                setYears(yearsData || []);
                setTeachers(teachersData || []);
            } else if (activeTab === "teachers") {
                const data = await API.getUsersByRole("teacher");
                setTeachers(data || []);
            } else if (activeTab === "students") {
                // Also fetch courses for the assignment dropdown
                const [studentsData, coursesData] = await Promise.all([
                    API.getUsersByRole("student"),
                    API.getCourses()
                ]);
                setStudents(studentsData || []);
                setCourses(coursesData || []);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, [activeTab]);

    // Handlers
    const handleDelete = async (id: string) => {
        if (!confirm("Are you sure? This cannot be undone.")) return;
        try {
            if (activeTab === 'majors') await API.deleteMajor(id);
            else if (activeTab === 'levels') await API.deleteYear(id);
            else if (activeTab === 'courses') await API.deleteCourse(id);
            fetchData();
        } catch (e) { alert("Failed to delete item"); }
    };

    const handleSave = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            if (activeTab === "majors") {
                await API.createMajor({
                    name: formData.name,
                    code: formData.code,
                    department: formData.department,
                    description: formData.description
                });
            } else if (activeTab === "levels") {
                await API.createYear({
                    name: formData.name,
                    level_order: parseInt(formData.level_order),
                    major_id: formData.major_id
                });
            } else if (activeTab === "courses") {
                if (selectedItem) {
                    // Update logic - only pass updateable fields
                    await API.updateCourse(selectedItem.id || selectedItem._id, {
                        name: formData.name,
                        description: formData.description,
                        credits: formData.credits ? parseInt(formData.credits) : undefined,
                        teacher_ids: formData.teacher_ids || []
                    });
                } else {
                    await API.createCourse({
                        name: formData.name,
                        code: formData.code,
                        credits: parseInt(formData.credits),
                        year_id: formData.year_id,
                        teacher_ids: formData.teacher_ids || []
                    });
                }
            } else if (activeTab === "students") {
                if (selectedItem) {
                    // Update student - only pass course_ids
                    await API.updateUser(selectedItem.id || selectedItem._id, {
                        course_ids: formData.course_ids || []
                    });
                } else {
                    // Create new student
                    await API.createUser({
                        name: formData.name,
                        email: formData.email,
                        password: formData.password || "student123",
                        role: "student",
                        school_id: formData.school_id,
                        course_ids: formData.course_ids || []
                    });
                }
            }
            setShowAddModal(false);
            setShowEditModal(false);
            fetchData();
        } catch (e) { alert("Operation failed"); console.error(e); }
    };

    const openEdit = (item: any) => {
        setSelectedItem(item);
        setFormData({ ...item }); // Pre-fill
        setShowEditModal(true);
    };

    return (
        <div className="space-y-6 relative">
            <div className="flex items-center justify-between">
                <h1 className="text-3xl font-bold text-gray-800 capitalize">Manage {activeTab}</h1>
                {activeTab !== 'teachers' && (
                    <button
                        onClick={() => { setFormData({}); setShowAddModal(true); }}
                        className="flex items-center gap-2 rounded-xl bg-green-500 px-4 py-2 font-bold text-white shadow-[0_4px_0_0_#16a34a] active:translate-y-[2px] active:shadow-none transition-all"
                    >
                        <Plus size={20} />
                        Add {activeTab === 'students' ? 'Student' : activeTab.slice(0, -1)}
                    </button>
                )}
            </div>

            <div className="rounded-2xl bg-white p-6 shadow-sm border-2 border-gray-100 min-h-[400px]">
                {loading && <div className="text-center py-8 text-gray-400">Loading data...</div>}

                {!loading && (
                    <div className="grid grid-cols-1 gap-4">
                        {activeTab === "majors" && majors.map((item, i) => (
                            <div key={item.id || i} className="flex items-center justify-between rounded-xl border-2 border-gray-100 p-4 hover:bg-gray-50">
                                <div className="flex items-center gap-4">
                                    <div className="rounded-lg bg-purple-100 p-2 text-purple-500"><GraduationCap size={20} /></div>
                                    <div>
                                        <h3 className="font-bold text-gray-800">{item.name}</h3>
                                        <p className="text-sm text-gray-500">{item.code} - {item.department}</p>
                                    </div>
                                </div>
                                <button onClick={() => handleDelete(item.id)} className="text-red-400 hover:text-red-500"><Trash2 size={18} /></button>
                            </div>
                        ))}

                        {activeTab === "levels" && years.map((item, i) => (
                            <div key={item.id || i} className="flex items-center justify-between rounded-xl border-2 border-gray-100 p-4 hover:bg-gray-50">
                                <div className="flex items-center gap-4">
                                    <div className="rounded-lg bg-orange-100 p-2 text-orange-500"><Calendar size={20} /></div>
                                    <div>
                                        <h3 className="font-bold text-gray-800">{item.name}</h3>
                                        <p className="text-sm text-gray-500">Level {item.level_order}</p>
                                    </div>
                                </div>
                                <button onClick={() => handleDelete(item.id)} className="text-red-400 hover:text-red-500"><Trash2 size={18} /></button>
                            </div>
                        ))}

                        {activeTab === "courses" && courses.map((item, i) => (
                            <div key={item.id || i} className="flex items-center justify-between rounded-xl border-2 border-gray-100 p-4 hover:bg-gray-50">
                                <div className="flex items-center gap-4">
                                    <div className="rounded-lg bg-blue-100 p-2 text-blue-500"><BookOpen size={20} /></div>
                                    <div>
                                        <h3 className="font-bold text-gray-800">{item.name} {item.teacher_ids?.length > 0 && <span className="text-xs ml-2 rounded-md bg-green-100 px-2 py-0.5 text-green-600 font-bold">Linked</span>}</h3>
                                        <p className="text-sm text-gray-500">{item.credits} Credits</p>
                                    </div>
                                </div>
                                <div className="flex gap-2">
                                    <button onClick={() => openEdit(item)} className="text-blue-400 hover:text-blue-500"><Edit size={18} /></button>
                                    <button onClick={() => handleDelete(item.id)} className="text-red-400 hover:text-red-500"><Trash2 size={18} /></button>
                                </div>
                            </div>
                        ))}

                        {activeTab === "teachers" && teachers.map((item, i) => (
                            <div key={item.id || i} className="flex items-center justify-between rounded-xl border-2 border-gray-100 p-4 hover:bg-gray-50">
                                <div className="flex items-center gap-4">
                                    <div className="rounded-lg bg-green-100 p-2 text-green-500"><Users size={20} /></div>
                                    <div>
                                        <h3 className="font-bold text-gray-800">{item.name}</h3>
                                        <p className="text-sm text-gray-500">{item.email}</p>
                                    </div>
                                </div>
                            </div>
                        ))}

                        {activeTab === "students" && students.map((item, i) => (
                            <div key={item.id || i} className="flex items-center justify-between rounded-xl border-2 border-gray-100 p-4 hover:bg-gray-50">
                                <div className="flex items-center gap-4">
                                    <div className="rounded-lg bg-indigo-100 p-2 text-indigo-500"><Users size={20} /></div>
                                    <div>
                                        <h3 className="font-bold text-gray-800">{item.name}</h3>
                                        <p className="text-sm text-gray-500">{item.email}</p>
                                        {item.course_ids?.length > 0 && <span className="text-xs rounded-md bg-green-100 px-2 py-0.5 text-green-600 font-bold">{item.course_ids.length} Courses</span>}
                                    </div>
                                </div>
                                <button onClick={() => openEdit(item)} className="text-blue-400 hover:text-blue-500"><Edit size={18} /></button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Generic Modal for Adding/Editing */}
            {(showAddModal || showEditModal) && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
                    <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl max-h-[90vh] overflow-y-auto">
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="text-xl font-bold text-gray-800">{showEditModal ? 'Edit' : 'Add'} {activeTab.slice(0, -1)}</h3>
                            <button onClick={() => { setShowAddModal(false); setShowEditModal(false) }} className="text-gray-400 hover:text-gray-600">
                                <X size={24} />
                            </button>
                        </div>
                        <form onSubmit={handleSave} className="space-y-4">
                            {/* Dynamic Fields based on activeTab */}
                            {activeTab === 'majors' && (
                                <>
                                    <input required placeholder="Major Name" className="input-field" value={formData.name || ''} onChange={e => setFormData({ ...formData, name: e.target.value })} />
                                    <input required placeholder="Code (e.g. CS)" className="input-field" value={formData.code || ''} onChange={e => setFormData({ ...formData, code: e.target.value })} />
                                    <input required placeholder="Department" className="input-field" value={formData.department || ''} onChange={e => setFormData({ ...formData, department: e.target.value })} />
                                </>
                            )}

                            {activeTab === 'levels' && (
                                <>
                                    <input required placeholder="Level Name (e.g. 1st Year)" className="input-field" value={formData.name || ''} onChange={e => setFormData({ ...formData, name: e.target.value })} />
                                    <input required type="number" placeholder="Order (1, 2, 3...)" className="input-field" value={formData.level_order || ''} onChange={e => setFormData({ ...formData, level_order: e.target.value })} />
                                    <select className="input-field" required value={formData.major_id || ''} onChange={e => setFormData({ ...formData, major_id: e.target.value })}>
                                        <option value="">Select Major</option>
                                        {/* Need to fetch majors if not already fetched, but assume we have them or simple workaround */}
                                        {majors.length === 0 && <option disabled>No majors loaded. Switch tab first.</option>}
                                        {majors.map(m => <option key={m.id || m._id} value={m.id || m._id}>{m.name}</option>)}
                                    </select>
                                </>
                            )}

                            {activeTab === 'courses' && (
                                <>
                                    <input required placeholder="Course Name" className="input-field" value={formData.name || ''} onChange={e => setFormData({ ...formData, name: e.target.value })} />
                                    <input required placeholder="Code" className="input-field" value={formData.code || ''} onChange={e => setFormData({ ...formData, code: e.target.value })} />
                                    <input required type="number" placeholder="Credits" className="input-field" value={formData.credits || ''} onChange={e => setFormData({ ...formData, credits: e.target.value })} />

                                    <label className="text-sm font-bold text-gray-500">Assign Level (Year)</label>
                                    <select className="input-field" required value={formData.year_id || ''} onChange={e => setFormData({ ...formData, year_id: e.target.value })}>
                                        <option value="">Select Level</option>
                                        {years.length === 0 && <option disabled>No levels loaded. Please load levels first.</option>}
                                        {years.map(y => <option key={y.id || y._id} value={y.id || y._id}>{y.name}</option>)}
                                    </select>

                                    <label className="text-sm font-bold text-gray-500">Assign Teachers</label>
                                    <div className="max-h-32 overflow-y-auto rounded-xl border-2 border-gray-100 p-2">
                                        {teachers.length === 0 && <p className="text-xs text-gray-400">Loading teachers...</p>}
                                        {teachers.map(t => (
                                            <label key={t.id || t._id} className="flex items-center gap-2 p-1 hover:bg-gray-50">
                                                <input
                                                    type="checkbox"
                                                    checked={(formData.teacher_ids || []).includes(t.id || t._id)}
                                                    onChange={(e) => {
                                                        const current = formData.teacher_ids || [];
                                                        const teacherId = t.id || t._id;
                                                        if (e.target.checked) setFormData({ ...formData, teacher_ids: [...current, teacherId] });
                                                        else setFormData({ ...formData, teacher_ids: current.filter((id: any) => id !== teacherId) });
                                                    }}
                                                />
                                                <span className="text-sm font-medium text-gray-700">{t.name}</span>
                                            </label>
                                        ))}
                                    </div>
                                </>
                            )}

                            {activeTab === 'students' && (
                                <>
                                    {!selectedItem && (
                                        <>
                                            <input required placeholder="Student Name" className="input-field" value={formData.name || ''} onChange={e => setFormData({ ...formData, name: e.target.value })} />
                                            <input required type="email" placeholder="Email" className="input-field" value={formData.email || ''} onChange={e => setFormData({ ...formData, email: e.target.value })} />
                                            <input placeholder="Password (default: student123)" className="input-field" value={formData.password || ''} onChange={e => setFormData({ ...formData, password: e.target.value })} />
                                        </>
                                    )}
                                    
                                    <label className="text-sm font-bold text-gray-500">Assign Courses</label>
                                    <div className="max-h-32 overflow-y-auto rounded-xl border-2 border-gray-100 p-2">
                                        {courses.length === 0 && <p className="text-xs text-gray-400">Loading courses...</p>}
                                        {courses.map(c => (
                                            <label key={c.id || c._id} className="flex items-center gap-2 p-1 hover:bg-gray-50">
                                                <input
                                                    type="checkbox"
                                                    checked={(formData.course_ids || []).includes(c.id || c._id)}
                                                    onChange={(e) => {
                                                        const current = formData.course_ids || [];
                                                        const courseId = c.id || c._id;
                                                        if (e.target.checked) setFormData({ ...formData, course_ids: [...current, courseId] });
                                                        else setFormData({ ...formData, course_ids: current.filter((id: any) => id !== courseId) });
                                                    }}
                                                />
                                                <span className="text-sm font-medium text-gray-700">{c.name}</span>
                                            </label>
                                        ))}
                                    </div>
                                </>
                            )}

                            <button type="submit" className="w-full rounded-xl bg-blue-500 p-3 font-bold text-white shadow-[0_4px_0_0_#2563eb] active:translate-y-[2px] active:shadow-none transition-all">
                                Save Changes
                            </button>
                        </form>
                    </div>
                </div>
            )}

            {/* Styles for input */}
            <style jsx>{`
        .input-field {
            width: 100%;
            border-radius: 0.75rem;
            border: 2px solid #e5e7eb;
            padding: 0.75rem;
            outline: none;
            transition: border-color 0.2s;
        }
        .input-field:focus {
            border-color: #3b82f6;
        }
      `}</style>
        </div>
    );
}
