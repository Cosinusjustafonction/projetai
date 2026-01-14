"use client";

import { useEffect, useState } from "react";
import { User, Flame, Zap, Target, Award } from "lucide-react";

export default function ProfilePage() {
    const [user, setUser] = useState<any>(null);

    useEffect(() => {
        const userStr = localStorage.getItem("user");
        if (userStr) {
            try {
                setUser(JSON.parse(userStr));
            } catch (e) { }
        }
    }, []);

    if (!user) return (
        <div className="flex items-center justify-center py-20">
            <div className="duo-loader"></div>
        </div>
    );

    return (
        <div className="space-y-6">
            <h1 className="text-3xl font-black text-primary">Profile</h1>

            <div className="duo-card flex flex-col items-center justify-center gap-4 p-8">
                <div className="duo-avatar w-24 h-24 text-4xl">
                    {user.name?.[0]?.toUpperCase() || "U"}
                </div>
                <div className="text-center">
                    <h2 className="text-2xl font-black text-primary">{user.name}</h2>
                    <p className="font-bold text-secondary">{user.email}</p>
                    <div className="mt-4 duo-badge duo-badge-green">
                        {user.role}
                    </div>
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="duo-card text-center p-6">
                    <Flame className="mx-auto text-[#ff9600] mb-2" size={32} />
                    <p className="text-3xl font-black text-primary">7</p>
                    <p className="text-xs font-bold text-muted uppercase">Day Streak</p>
                </div>
                <div className="duo-card text-center p-6">
                    <Zap className="mx-auto text-[#1cb0f6] mb-2" size={32} />
                    <p className="text-3xl font-black text-primary">1,250</p>
                    <p className="text-xs font-bold text-muted uppercase">Total XP</p>
                </div>
                <div className="duo-card text-center p-6">
                    <Target className="mx-auto text-[#58cc02] mb-2" size={32} />
                    <p className="text-3xl font-black text-primary">85%</p>
                    <p className="text-xs font-bold text-muted uppercase">Accuracy</p>
                </div>
                <div className="duo-card text-center p-6">
                    <Award className="mx-auto text-[#ce82ff] mb-2" size={32} />
                    <p className="text-3xl font-black text-primary">12</p>
                    <p className="text-xs font-bold text-muted uppercase">Badges</p>
                </div>
            </div>

            {/* Account Info */}
            <div className="duo-card">
                <h3 className="mb-4 font-black text-primary">Account Information</h3>
                <div className="grid grid-cols-2 gap-4">
                    <div className="rounded-xl border-2 border-default p-4 bg-secondary">
                        <p className="text-xs font-bold text-muted uppercase">Joined</p>
                        <p className="font-bold text-primary">January 2025</p>
                    </div>
                    <div className="rounded-xl border-2 border-default p-4 bg-secondary">
                        <p className="text-xs font-bold text-muted uppercase">Status</p>
                        <p className="font-bold text-duo-green">Active</p>
                    </div>
                </div>
            </div>
        </div>
    );
}
