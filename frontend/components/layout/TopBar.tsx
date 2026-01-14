"use client";

import { Bell, Settings, LogOut, Flame, Zap, Menu, Moon, Sun } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useTheme } from "next-themes";

type TopBarProps = {
    title?: string;
};

export function TopBar({ title = "Learn" }: TopBarProps) {
    const router = useRouter();
    const { theme, setTheme } = useTheme();
    const [user, setUser] = useState<any>(null);
    const [streak, setStreak] = useState(7);
    const [gems, setGems] = useState(250);
    const [mounted, setMounted] = useState(false);

    useEffect(() => {
        setMounted(true);
        const userStr = localStorage.getItem("user");
        if (userStr) {
            try {
                setUser(JSON.parse(userStr));
            } catch (e) {
                console.error(e);
            }
        }
    }, []);

    const handleLogout = () => {
        localStorage.removeItem("user");
        router.push("/login");
    };

    return (
        <header className="sticky top-0 z-50 border-b-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-[#131f24] px-4 py-3 transition-colors duration-300">
            <div className="flex items-center justify-between">
                {/* Left: Menu + Title */}
                <div className="flex items-center gap-3">
                    <button className="lg:hidden text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200 transition-colors">
                        <Menu className="h-6 w-6" />
                    </button>
                    <span className="text-lg font-black tracking-tight text-gray-800 dark:text-white lg:text-2xl">
                        {title}
                    </span>
                </div>

                {/* Right: Status Icons & Profile */}
                <div className="flex items-center gap-2 lg:gap-3">
                    {/* Streak */}
                    <div className="hidden sm:flex items-center gap-1.5 rounded-xl border-2 border-orange-200 dark:border-orange-800 bg-orange-50 dark:bg-orange-950/40 px-2.5 py-1.5 transition-colors">
                        <Flame className="text-orange-500" size={18} />
                        <span className="font-bold text-sm text-orange-600 dark:text-orange-400">{streak}</span>
                    </div>

                    {/* XP/Points */}
                    <div className="hidden sm:flex items-center gap-1.5 rounded-xl border-2 border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/40 px-2.5 py-1.5 transition-colors">
                        <Zap className="text-blue-500" size={18} />
                        <span className="font-bold text-sm text-blue-600 dark:text-blue-400">{gems}</span>
                    </div>

                    {/* Theme Toggle */}
                    <button
                        onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
                        className="rounded-xl border-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-2 hover:bg-gray-50 dark:hover:bg-gray-700 active:scale-95 transition-all"
                        aria-label="Toggle theme"
                    >
                        {mounted && (theme === "dark" ? (
                            <Sun size={18} className="text-yellow-500" />
                        ) : (
                            <Moon size={18} className="text-gray-600" />
                        ))}
                    </button>

                    {/* Notifications */}
                    <button className="relative rounded-xl border-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-2 hover:bg-gray-50 dark:hover:bg-gray-700 active:scale-95 transition-all">
                        <Bell size={18} className="text-gray-600 dark:text-gray-300" />
                        <span className="absolute -right-1 -top-1 flex h-4 w-4 items-center justify-center rounded-full bg-[#ff4b4b] text-xs font-bold text-white">
                            3
                        </span>
                    </button>

                    {/* Settings */}
                    <button 
                        onClick={() => router.push('/settings')}
                        className="hidden sm:block rounded-xl border-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-2 hover:bg-gray-50 dark:hover:bg-gray-700 active:scale-95 transition-all"
                    >
                        <Settings size={18} className="text-gray-600 dark:text-gray-300" />
                    </button>

                    {/* Profile */}
                    <button 
                        onClick={() => router.push('/profile')}
                        className="flex items-center gap-2 rounded-xl border-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 px-2 py-1.5 hover:bg-gray-50 dark:hover:bg-gray-700 active:scale-95 transition-all"
                    >
                        <div className="h-7 w-7 rounded-full bg-gradient-to-br from-[#58cc02] to-[#1cb0f6] flex items-center justify-center text-white text-sm font-bold">
                            {user?.name?.[0]?.toUpperCase() || "U"}
                        </div>
                        <span className="hidden md:block font-bold text-sm text-gray-700 dark:text-gray-200">{user?.name || "User"}</span>
                    </button>

                    {/* Logout */}
                    <button
                        onClick={handleLogout}
                        className="rounded-xl border-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-2 hover:bg-red-50 dark:hover:bg-red-950/50 hover:border-red-300 dark:hover:border-red-800 active:scale-95 transition-all"
                    >
                        <LogOut size={18} className="text-gray-600 dark:text-gray-300" />
                    </button>
                </div>
            </div>
        </header>
    );
}
