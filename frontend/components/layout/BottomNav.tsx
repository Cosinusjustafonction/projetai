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
    GraduationCap,
    Presentation,
    Users
} from "lucide-react";

export function BottomNav() {
    const pathname = usePathname();
    const searchParams = useSearchParams();
    const [role, setRole] = useState<string>("student");

    useEffect(() => {
        const userStr = localStorage.getItem("user");
        if (userStr) {
            try {
                const user = JSON.parse(userStr);
                setRole(user.role || "student");
            } catch (e) { console.error(e); }
        }
    }, []);

    const navMenus: Record<string, { href: string; icon: any; label: string }[]> = {
        admin: [
            { href: "/admin", icon: School, label: "Schools" },
            { href: "/admin?tab=users", icon: Users, label: "Users" },
            { href: "/settings", icon: Settings, label: "Settings" },
        ],
        responsible: [
            { href: "/responsible?tab=majors", icon: GraduationCap, label: "Majors" },
            { href: "/responsible?tab=levels", icon: BookOpen, label: "Levels" },
            { href: "/responsible?tab=courses", icon: Presentation, label: "Courses" },
            { href: "/settings", icon: Settings, label: "Settings" },
        ],
        teacher: [
            { href: "/teacher", icon: Presentation, label: "Courses" },
            { href: "/settings", icon: Settings, label: "Settings" },
        ],
        student: [
            { href: "/learn", icon: Home, label: "Learn" },
            { href: "/practice", icon: BookOpen, label: "Practice" },
            { href: "/leaderboard", icon: Trophy, label: "Leaderboard" },
            { href: "/profile", icon: User, label: "Profile" },
        ]
    };

    const navItems = navMenus[role] || navMenus["student"];

    return (
        <nav className="duo-bottom-nav fixed bottom-0 left-0 z-50 flex h-20 w-full items-center justify-around px-2 lg:hidden shadow-[0_-2px_10px_rgba(0,0,0,0.05)] dark:shadow-[0_-2px_10px_rgba(0,0,0,0.3)]">
            {navItems.map((item, index) => {
                const currentPath = pathname + (searchParams.toString() ? `?${searchParams.toString()}` : "");
                const isActive = currentPath === item.href;
                return (
                    <Link
                        key={item.href + index}
                        href={item.href}
                        className={cn(
                            "duo-bottom-nav-link",
                            isActive && "active"
                        )}
                    >
                        <div className={cn(
                            "duo-nav-icon",
                            isActive && "active"
                        )}>
                            <item.icon className="h-6 w-6" strokeWidth={isActive ? 2.5 : 2} />
                        </div>
                        <span className="font-bold">
                            {item.label}
                        </span>
                    </Link>
                );
            })}
        </nav>
    );
}
