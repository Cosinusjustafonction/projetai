"use client";

import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import { useEffect, useState } from "react";
import { Moon, Sun, LogOut, Bell, Shield, User, Globe } from "lucide-react";

export default function SettingsPage() {
    const router = useRouter();
    const { theme, setTheme } = useTheme();
    const [mounted, setMounted] = useState(false);

    useEffect(() => {
        setMounted(true);
    }, []);

    const handleLogout = () => {
        localStorage.removeItem("user");
        router.push("/login");
    };

    return (
        <div className="space-y-6">
            <h1 className="text-3xl font-black text-primary">Settings</h1>

            <div className="space-y-4">
                {/* Appearance */}
                <div className="duo-card">
                    <div className="flex items-center gap-3 mb-4">
                        {mounted && theme === "dark" ? (
                            <Moon className="text-[#ce82ff]" size={24} />
                        ) : (
                            <Sun className="text-[#ff9600]" size={24} />
                        )}
                        <h3 className="font-black text-primary">Appearance</h3>
                    </div>
                    <div className="flex items-center justify-between p-4 rounded-xl bg-secondary">
                        <span className="font-bold text-secondary">Dark Mode</span>
                        {mounted && (
                            <button
                                onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
                                className={`relative h-8 w-14 rounded-full p-1 transition-colors ${
                                    theme === "dark" ? "bg-[#58cc02]" : "bg-gray-300 dark:bg-gray-600"
                                }`}
                            >
                                <div
                                    className={`h-6 w-6 rounded-full bg-white shadow-md transition-transform ${
                                        theme === "dark" ? "translate-x-6" : "translate-x-0"
                                    }`}
                                />
                            </button>
                        )}
                    </div>
                </div>

                {/* Notifications */}
                <div className="duo-card">
                    <div className="flex items-center gap-3 mb-4">
                        <Bell className="text-[#1cb0f6]" size={24} />
                        <h3 className="font-black text-primary">Notifications</h3>
                    </div>
                    <div className="space-y-3">
                        <div className="flex items-center justify-between p-4 rounded-xl bg-secondary">
                            <span className="font-bold text-secondary">Daily Reminders</span>
                            <button className="h-8 w-14 rounded-full bg-[#58cc02] p-1">
                                <div className="h-6 w-6 rounded-full bg-white shadow-md translate-x-6" />
                            </button>
                        </div>
                        <div className="flex items-center justify-between p-4 rounded-xl bg-secondary">
                            <span className="font-bold text-secondary">Weekly Progress</span>
                            <button className="h-8 w-14 rounded-full bg-[#58cc02] p-1">
                                <div className="h-6 w-6 rounded-full bg-white shadow-md translate-x-6" />
                            </button>
                        </div>
                    </div>
                </div>

                {/* Account */}
                <div className="duo-card">
                    <div className="flex items-center gap-3 mb-4">
                        <User className="text-[#ff9600]" size={24} />
                        <h3 className="font-black text-primary">Account</h3>
                    </div>
                    <div className="space-y-3">
                        <button className="w-full flex items-center justify-between p-4 rounded-xl bg-secondary hover:bg-tertiary transition-colors">
                            <span className="font-bold text-secondary">Edit Profile</span>
                            <span className="text-muted">→</span>
                        </button>
                        <button className="w-full flex items-center justify-between p-4 rounded-xl bg-secondary hover:bg-tertiary transition-colors">
                            <span className="font-bold text-secondary">Change Password</span>
                            <span className="text-muted">→</span>
                        </button>
                    </div>
                </div>

                {/* Sign Out */}
                <button
                    onClick={handleLogout}
                    className="w-full flex items-center justify-center gap-3 rounded-xl border-2 border-[#ff4b4b]/30 bg-[#ff4b4b]/10 p-4 font-bold text-[#ff4b4b] transition-colors hover:bg-[#ff4b4b]/20 uppercase"
                >
                    <LogOut size={20} />
                    Sign Out
                </button>
            </div>
        </div>
    );
}
