"use client";

import { Trophy, Crown, Flame } from "lucide-react";

export default function LeaderboardPage() {
    const topUsers = [
        { rank: 1, name: "Alice Johnson", points: 2850, streak: 45 },
        { rank: 2, name: "Bob Smith", points: 2420, streak: 32 },
        { rank: 3, name: "Charlie Brown", points: 2150, streak: 28 },
        { rank: 4, name: "Diana Prince", points: 1980, streak: 24 },
        { rank: 5, name: "Ethan Hunt", points: 1750, streak: 20 },
        { rank: 6, name: "Fiona Green", points: 1620, streak: 18 },
        { rank: 7, name: "George Wilson", points: 1540, streak: 16 },
        { rank: 8, name: "Hannah Lee", points: 1480, streak: 15 },
        { rank: 9, name: "Ian Cooper", points: 1420, streak: 14 },
        { rank: 10, name: "Julia Martinez", points: 1380, streak: 13 },
    ];

    return (
        <div className="min-h-screen pb-24 lg:pb-8">
            <div className="max-w-4xl mx-auto space-y-8">
                {/* Header */}
                <div className="text-center space-y-3">
                    <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-gradient-to-br from-yellow-400 to-orange-500 text-white mb-2">
                        <Trophy size={40} />
                    </div>
                    <h1 className="text-4xl font-black text-primary">Leaderboard</h1>
                    <p className="text-lg text-secondary">Top performers this month</p>
                </div>

                {/* Top 3 Podium */}
                <div className="grid grid-cols-3 gap-4 items-end mb-8">
                    {/* 2nd Place */}
                    <div className="text-center">
                        <div className="duo-podium-avatar duo-podium-avatar-silver mx-auto relative">
                            {topUsers[1].name[0]}
                            <div className="absolute -top-2 -right-2 w-8 h-8 rounded-full bg-gray-400 flex items-center justify-center text-white font-bold text-sm border-2 border-card">
                                2
                            </div>
                        </div>
                        <div className="duo-card rounded-t-2xl p-4 h-32">
                            <h3 className="font-black text-primary mb-1 text-sm">{topUsers[1].name}</h3>
                            <p className="text-2xl font-black text-duo-blue">{topUsers[1].points}</p>
                            <p className="text-xs text-muted">points</p>
                        </div>
                    </div>

                    {/* 1st Place */}
                    <div className="text-center">
                        <Crown className="mx-auto text-yellow-400 mb-2 animate-bounce" size={32} />
                        <div className="duo-podium-avatar duo-podium-avatar-gold w-24 h-24 text-3xl mx-auto relative">
                            {topUsers[0].name[0]}
                            <div className="absolute -top-2 -right-2 w-10 h-10 rounded-full bg-yellow-400 flex items-center justify-center text-white font-bold text-lg border-2 border-card">
                                1
                            </div>
                        </div>
                        <div className="duo-card rounded-t-2xl p-4 h-40 border-yellow-400/50">
                            <h3 className="font-black text-primary mb-1">{topUsers[0].name}</h3>
                            <p className="text-3xl font-black text-duo-green">{topUsers[0].points}</p>
                            <p className="text-xs text-muted">points</p>
                        </div>
                    </div>

                    {/* 3rd Place */}
                    <div className="text-center">
                        <div className="duo-podium-avatar duo-podium-avatar-bronze mx-auto relative">
                            {topUsers[2].name[0]}
                            <div className="absolute -top-2 -right-2 w-8 h-8 rounded-full bg-orange-500 flex items-center justify-center text-white font-bold text-sm border-2 border-card">
                                3
                            </div>
                        </div>
                        <div className="duo-card rounded-t-2xl p-4 h-28">
                            <h3 className="font-black text-primary mb-1 text-sm">{topUsers[2].name}</h3>
                            <p className="text-2xl font-black text-duo-blue">{topUsers[2].points}</p>
                            <p className="text-xs text-muted">points</p>
                        </div>
                    </div>
                </div>

                {/* Rest of Rankings */}
                <div className="duo-card">
                    <div className="space-y-3">
                        {topUsers.slice(3).map((user) => (
                            <div 
                                key={user.rank}
                                className="duo-rank-item"
                            >
                                <div className="duo-rank-number">
                                    {user.rank}
                                </div>
                                <div className="w-12 h-12 rounded-full bg-gradient-to-br from-[#1cb0f6] to-[#ce82ff] flex items-center justify-center text-white font-black text-lg shrink-0">
                                    {user.name[0]}
                                </div>
                                <div className="flex-1 min-w-0">
                                    <h3 className="font-black text-primary">{user.name}</h3>
                                    <p className="text-sm text-secondary flex items-center gap-1">
                                        <Flame size={14} className="text-duo-orange" /> {user.streak} day streak
                                    </p>
                                </div>
                                <div className="text-right">
                                    <p className="text-2xl font-black text-duo-blue">{user.points}</p>
                                    <p className="text-xs text-muted">points</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
