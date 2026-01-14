"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { API } from "@/lib/api";
import { Sun, Moon } from "lucide-react";
import { useTheme } from "next-themes";

export default function LoginPage() {
    const router = useRouter();
    const { theme, setTheme } = useTheme();
    const [email, setEmail] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);
    const [mounted, setMounted] = useState(false);

    useState(() => {
        setMounted(true);
    });

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError("");

        try {
            const res = await API.login(email);
            localStorage.setItem("user", JSON.stringify(res.user));

            const role = res.role;
            if (role === 'admin') router.push('/admin');
            else if (role === 'responsible') router.push('/responsible');
            else if (role === 'teacher') router.push('/teacher');
            else router.push('/learn');

        } catch (err: any) {
            setError(err.message || "Login failed");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex min-h-screen w-full items-center justify-center bg-secondary p-6">
            {/* Theme Toggle */}
            <button
                onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
                className="fixed top-6 right-6 rounded-xl border-2 border-default bg-card p-3 hover:bg-hover transition-all"
                aria-label="Toggle theme"
            >
                {mounted && (theme === "dark" ? (
                    <Sun size={20} className="text-yellow-500" />
                ) : (
                    <Moon size={20} className="text-secondary" />
                ))}
            </button>

            <div className="w-full max-w-md">
                {/* Logo */}
                <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-[#58cc02] to-[#1cb0f6] mb-4">
                        <span className="text-white font-black text-4xl">E</span>
                    </div>
                    <h1 className="text-4xl font-black text-duo-green">EduLingo</h1>
                    <p className="text-secondary mt-2">Learn. Practice. Master.</p>
                </div>

                {/* Login Card */}
                <div className="duo-card">
                    <h2 className="text-2xl font-black text-primary text-center mb-6">Welcome Back!</h2>

                    <form onSubmit={handleLogin} className="space-y-5">
                        <div>
                            <label className="block text-sm font-bold text-secondary mb-2">Email Address</label>
                            <input
                                type="email"
                                required
                                className="duo-input"
                                placeholder="name@school.com"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                            />
                        </div>

                        {error && (
                            <div className="rounded-xl bg-[#ff4b4b]/10 border-2 border-[#ff4b4b]/30 p-4 text-sm text-[#ff4b4b] font-bold">
                                {error}
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={loading}
                            className="btn-duo btn-duo-green w-full"
                        >
                            {loading ? (
                                <span className="flex items-center justify-center gap-2">
                                    <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                                    Logging in...
                                </span>
                            ) : (
                                "LOGIN"
                            )}
                        </button>
                    </form>

                    <div className="mt-8 pt-6 border-t-2 border-default">
                        <p className="text-center text-xs font-bold text-muted mb-3">DEMO CREDENTIALS</p>
                        <div className="grid grid-cols-2 gap-2 text-xs">
                            <button 
                                onClick={() => setEmail("admin@mta.ma")}
                                className="duo-badge duo-badge-blue cursor-pointer hover:opacity-80"
                            >
                                Admin
                            </button>
                            <button 
                                onClick={() => setEmail("resp@mta.ma")}
                                className="duo-badge duo-badge-green cursor-pointer hover:opacity-80"
                            >
                                Responsible
                            </button>
                            <button 
                                onClick={() => setEmail("teacher@mta.ma")}
                                className="duo-badge duo-badge-blue cursor-pointer hover:opacity-80"
                            >
                                Teacher
                            </button>
                            <button 
                                onClick={() => setEmail("student@mta.ma")}
                                className="duo-badge duo-badge-green cursor-pointer hover:opacity-80"
                            >
                                Student
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
