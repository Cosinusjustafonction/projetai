"use client";

import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import { cn } from "@/lib/utils";
import { useEffect, useState } from "react";
import {
    Home,
    BookOpen,
    Trophy,
    User,
    Settings,
    School,
    Users,
    GraduationCap,
    Presentation,
    Flame,
    Zap
} from "lucide-react";

export function Sidebar() {
    const pathname = usePathname();
    const searchParams = useSearchParams();
    const [role, setRole] = useState<string>("student");
    const [userName, setUserName] = useState<string>("");

    useEffect(() => {
        const userStr = localStorage.getItem("user");
        if (userStr) {
            try {
                const user = JSON.parse(userStr);
                setRole(user.role || "student");
                setUserName(user.name || "User");
            } catch (e) {
                console.error("Failed to parse user", e);
            }
        }
    }, []);

    const navMenus: Record<string, { label: string; href: string; icon: any }[]> = {
        admin: [
            { label: "Dashboard", href: "/admin", icon: School },
            { label: "Users", href: "/admin?tab=users", icon: Users },
            { label: "Settings", href: "/settings", icon: Settings },
        ],
        responsible: [
            { label: "Majors", href: "/responsible?tab=majors", icon: GraduationCap },
            { label: "Levels", href: "/responsible?tab=levels", icon: BookOpen },
            { label: "Courses", href: "/responsible?tab=courses", icon: Presentation },
            { label: "Teachers", href: "/responsible?tab=teachers", icon: Users },
            { label: "Students", href: "/responsible?tab=students", icon: Users },
            { label: "Settings", href: "/settings", icon: Settings },
        ],
        teacher: [
            { label: "My Courses", href: "/teacher", icon: Presentation },
            { label: "Settings", href: "/settings", icon: Settings },
        ],
        student: [
            { label: "Learn", href: "/learn", icon: Home },
            { label: "Practice", href: "/practice", icon: BookOpen },
            { label: "Leaderboards", href: "/leaderboard", icon: Trophy },
            { label: "Profile", href: "/profile", icon: User },
            { label: "Settings", href: "/settings", icon: Settings },
        ]
    };

    const navItems = navMenus[role] || navMenus["student"];

    return (
        <aside className="fixed left-0 top-0 hidden h-full w-[256px] flex-col border-r-2 border-gray-200 dark:border-gray-700 bg-white dark:bg-[#131f24] p-4 lg:flex transition-colors duration-300">
            {/* Logo */}
            <div className="mb-6 px-4">
                <Link href="/" className="flex items-center gap-2">
                    <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-400 to-green-600 flex items-center justify-center">
                        <span className="text-white font-black text-lg">E</span>
                    </div>
                    <span className="text-2xl font-black tracking-tight text-[#58cc02]">
                        EduLingo
                    </span>
                </Link>
            </div>

            {/* Stats for students */}
            {role === "student" && (
                <div className="mb-6 px-2 flex gap-2">
                    <div className="flex-1 rounded-xl border-2 border-orange-200 dark:border-orange-900 bg-orange-50 dark:bg-orange-950/30 p-3 text-center">
                        <Flame className="mx-auto text-orange-500 mb-1" size={20} />
                        <p className="text-lg font-black text-orange-600 dark:text-orange-400">7</p>
                        <p className="text-xs font-bold text-orange-500/70 dark:text-orange-400/70">Streak</p>
                    </div>
                    <div className="flex-1 rounded-xl border-2 border-blue-200 dark:border-blue-900 bg-blue-50 dark:bg-blue-950/30 p-3 text-center">
                        <Zap className="mx-auto text-blue-500 mb-1" size={20} />
                        <p className="text-lg font-black text-blue-600 dark:text-blue-400">250</p>
                        <p className="text-xs font-bold text-blue-500/70 dark:text-blue-400/70">XP</p>
                    </div>
                </div>
            )}

            {/* Navigation */}
            <nav className="flex-1 space-y-1">
                {navItems.map((item) => {
                    const currentPath = pathname + (searchParams.toString() ? `?${searchParams.toString()}` : "");
                    const isActive = currentPath === item.href;
                    return (
                        <Link
                            key={item.label}
                            href={item.href}
                            className={cn(
                                "flex items-center gap-4 rounded-xl px-4 py-3 text-sm font-bold uppercase tracking-wide transition-all duration-200",
                                isActive
                                    ? "bg-[#ddf4ff] dark:bg-[#2b4a3e] text-[#1cb0f6] dark:text-[#58cc02] border-2 border-[#1cb0f6]/30 dark:border-[#58cc02]/30"
                                    : "text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-700 dark:hover:text-gray-200 border-2 border-transparent"
                            )}
                        >
                            <item.icon className={cn(
                                "h-6 w-6 transition-transform",
                                isActive && "scale-110"
                            )} />
                            {item.label}
                        </Link>
                    );
                })}
            </nav>

            {/* User Card */}
            <div className="mt-auto px-2 py-4">
                <div className="rounded-xl border-2 border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/50 p-4 transition-colors">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-purple-400 to-pink-500 flex items-center justify-center text-white font-bold">
                            {userName?.[0]?.toUpperCase() || "U"}
                        </div>
                        <div>
                            <p className="text-sm font-bold text-gray-800 dark:text-gray-100">{userName || "User"}</p>
                            <p className="text-xs font-bold text-gray-400 dark:text-gray-500 uppercase">{role}</p>
                        </div>
                    </div>
                </div>
            </div>
        </aside>
    );
}
