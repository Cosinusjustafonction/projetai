"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { API } from "@/lib/api";
import { Plus, School, Users, X, Loader2 } from "lucide-react";

export default function AdminDashboard() {
    const searchParams = useSearchParams();
    const [activeTab, setActiveTab] = useState("schools");

    useEffect(() => {
        const tab = searchParams.get("tab");
        if (tab === "users" || tab === "schools") {
            setActiveTab(tab);
        }
    }, [searchParams]);

    const [schools, setSchools] = useState<any[]>([]);
    const [users, setUsers] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [showAddSchool, setShowAddSchool] = useState(false);

    const [newSchoolName, setNewSchoolName] = useState("");
    const [newSchoolLocation, setNewSchoolLocation] = useState("");

    useEffect(() => {
        fetchSchools();
        if (activeTab === 'users') fetchUsers();
    }, [activeTab]);

    const fetchSchools = async () => {
        try {
            const data = await API.getSchools();
            setSchools(data || []);
        } catch (e) { console.error(e); }
        setLoading(false);
    };

    const fetchUsers = async () => {
        try {
            const data = await API.getUsers();
            setUsers(data || []);
        } catch (e) { console.error(e); }
    };

    const handleCreateSchool = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await API.createSchool({
                name: newSchoolName,
                location: newSchoolLocation,
                email: `info@${newSchoolName.toLowerCase().replace(/\s/g, '')}.com`,
                phone: "000000000",
                major_ids: []
            });
            setShowAddSchool(false);
            setNewSchoolName("");
            setNewSchoolLocation("");
            fetchSchools();
        } catch (e) {
            alert("Failed to create school");
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center py-20">
                <div className="duo-loader"></div>
            </div>
        );
    }

    return (
        <div className="space-y-6 relative">
            <h1 className="text-3xl font-black text-primary">Admin Dashboard</h1>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <div className="duo-card flex items-center gap-4">
                    <div className="w-14 h-14 rounded-xl bg-gradient-to-br from-[#1cb0f6] to-[#1899d6] flex items-center justify-center text-white">
                        <School size={28} />
                    </div>
                    <div>
                        <p className="text-sm font-bold text-muted uppercase">Total Schools</p>
                        <p className="text-3xl font-black text-primary">{schools.length}</p>
                    </div>
                </div>
                <div className="duo-card flex items-center gap-4">
                    <div className="w-14 h-14 rounded-xl bg-gradient-to-br from-[#58cc02] to-[#46a302] flex items-center justify-center text-white">
                        <Users size={28} />
                    </div>
                    <div>
                        <p className="text-sm font-bold text-muted uppercase">Total Users</p>
                        <p className="text-3xl font-black text-primary">{users.length > 0 ? users.length : '-'}</p>
                    </div>
                </div>
            </div>

            {/* Content Tabs */}
            <div className="duo-card min-h-[400px]">
                <div className="mb-6 flex gap-4 border-b-2 border-[var(--border-color)] pb-4">
                    <button
                        onClick={() => setActiveTab("schools")}
                        className={`text-sm font-bold uppercase transition-colors ${
                            activeTab === "schools" 
                                ? "text-[#1cb0f6]" 
                                : "text-muted hover:text-secondary"
                        }`}
                    >
                        Schools Manager
                    </button>
                    <button
                        onClick={() => setActiveTab("users")}
                        className={`text-sm font-bold uppercase transition-colors ${
                            activeTab === "users" 
                                ? "text-[#1cb0f6]" 
                                : "text-muted hover:text-secondary"
                        }`}
                    >
                        User Management
                    </button>
                </div>

                {activeTab === "schools" && (
                    <div className="space-y-4">
                        <div className="flex justify-end">
                            <button
                                onClick={() => setShowAddSchool(true)}
                                className="btn-duo btn-duo-green"
                            >
                                <Plus size={20} />
                                Add School
                            </button>
                        </div>
                        <div className="space-y-3">
                            {schools.map((school, idx) => (
                                <div 
                                    key={school.id || idx} 
                                    className="flex items-center justify-between rounded-xl border-2 border-[var(--border-color)] p-4 hover:bg-[var(--hover-bg)] transition-colors"
                                >
                                    <div>
                                        <h3 className="font-bold text-primary">{school.name}</h3>
                                        <p className="text-sm text-secondary">{school.location}</p>
                                    </div>
                                    <span className="duo-badge duo-badge-blue">Active</span>
                                </div>
                            ))}
                            {schools.length === 0 && (
                                <p className="text-center text-muted py-8">No schools found.</p>
                            )}
                        </div>
                    </div>
                )}

                {activeTab === "users" && (
                    <div className="space-y-3">
                        {users.map((user, idx) => (
                            <div 
                                key={user.id || idx} 
                                className="flex items-center justify-between rounded-xl border-2 border-[var(--border-color)] p-4 hover:bg-[var(--hover-bg)] transition-colors"
                            >
                                <div className="flex items-center gap-3">
                                    <div className="duo-avatar">
                                        {user.name?.[0]?.toUpperCase() || "U"}
                                    </div>
                                    <div>
                                        <h3 className="font-bold text-primary">{user.name}</h3>
                                        <p className="text-sm text-secondary">{user.email}</p>
                                    </div>
                                </div>
                                <span className={`duo-badge ${
                                    user.role === 'admin' ? 'bg-[#ff4b4b]/15 text-[#ff4b4b]' :
                                    user.role === 'teacher' ? 'bg-[#ce82ff]/15 text-[#ce82ff]' :
                                    'duo-badge-green'
                                }`}>
                                    {user.role}
                                </span>
                            </div>
                        ))}
                        {users.length === 0 && (
                            <p className="text-center text-muted py-8">No users found.</p>
                        )}
                    </div>
                )}
            </div>

            {/* Add School Modal */}
            {showAddSchool && (
                <div className="duo-modal-overlay">
                    <div className="duo-modal">
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="text-xl font-black text-primary">Add New School</h3>
                            <button onClick={() => setShowAddSchool(false)} className="text-muted hover:text-primary">
                                <X size={24} />
                            </button>
                        </div>
                        <form onSubmit={handleCreateSchool} className="space-y-4">
                            <div>
                                <label className="mb-2 block text-sm font-bold text-secondary">School Name</label>
                                <input
                                    required
                                    className="duo-input"
                                    placeholder="Enter school name"
                                    value={newSchoolName}
                                    onChange={(e) => setNewSchoolName(e.target.value)}
                                />
                            </div>
                            <div>
                                <label className="mb-2 block text-sm font-bold text-secondary">Location</label>
                                <input
                                    required
                                    className="duo-input"
                                    placeholder="Enter location"
                                    value={newSchoolLocation}
                                    onChange={(e) => setNewSchoolLocation(e.target.value)}
                                />
                            </div>
                            <button type="submit" className="btn-duo btn-duo-green w-full">
                                Create School
                            </button>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
