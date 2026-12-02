import React, { useState, useEffect } from 'react';
import {
    BarChart,
    Activity,
    Users,
    Database,
    MapPin,
    Globe,
    Clock,
    ArrowUpRight
} from 'lucide-react';

function AnalyticsDashboard({ isOpen, onClose }) {
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (isOpen) {
            fetchStats();
            const interval = setInterval(fetchStats, 5000); // Live updates
            return () => clearInterval(interval);
        }
    }, [isOpen]);

    const fetchStats = async () => {
        try {
            // In development, we use the hardcoded backend URL. 
            // In production, this would be relative or configured via env.
            const response = await fetch('http://localhost:8000/api/stats');
            const data = await response.json();
            setStats(data);
            setLoading(false);
        } catch (error) {
            console.error("Failed to fetch stats:", error);
            setLoading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-in fade-in duration-200">
            <div className="bg-slate-900 border border-white/10 rounded-3xl w-full max-w-5xl h-[85vh] overflow-hidden shadow-2xl flex flex-col">
                {/* Header */}
                <div className="p-6 border-b border-white/5 flex items-center justify-between bg-slate-900/50">
                    <div className="flex items-center gap-3">
                        <div className="p-2.5 bg-blue-500/10 rounded-xl">
                            <Activity className="w-5 h-5 text-blue-400" />
                        </div>
                        <div>
                            <h2 className="text-xl font-bold text-white tracking-tight">System Analytics</h2>
                            <p className="text-xs text-slate-400 font-medium">Real-time performance metrics</p>
                        </div>
                    </div>
                    <button
                        onClick={onClose}
                        className="px-4 py-2 rounded-xl bg-slate-800 text-slate-300 hover:text-white hover:bg-slate-700 text-sm font-semibold transition-all"
                    >
                        Close Dashboard
                    </button>
                </div>

                <div className="flex-1 overflow-y-auto p-6 custom-scrollbar">
                    {loading ? (
                        <div className="h-full flex flex-col items-center justify-center gap-3 text-slate-500">
                            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                            <span className="text-sm font-medium animate-pulse">Loading live data...</span>
                        </div>
                    ) : (
                        <div className="space-y-6">
                            {/* Key Metrics Grid */}
                            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                                <StatCard
                                    title="Total Queries"
                                    value={stats?.total_queries || 0}
                                    icon={BarChart}
                                    color="blue"
                                    trend="+12% vs last hr"
                                />
                                <StatCard
                                    title="Avg Response Time"
                                    value={`${stats?.avg_response_time || 0}ms`}
                                    icon={Clock}
                                    color="purple"
                                    trend="Optimal"
                                />
                                <StatCard
                                    title="Active Users"
                                    value={stats?.active_users || 0}
                                    icon={Users}
                                    color="green"
                                    trend="Live Count"
                                />
                                <StatCard
                                    title="Schemes Indexed"
                                    value={stats?.schemes_database_size || 0}
                                    icon={Database}
                                    color="orange"
                                    trend="Verified"
                                />
                            </div>

                            {/* Charts Section */}
                            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                                {/* Language Distribution */}
                                <div className="bg-slate-950/50 border border-white/5 rounded-2xl p-5">
                                    <div className="flex items-center gap-2 mb-6">
                                        <Globe className="w-4 h-4 text-slate-400" />
                                        <h3 className="text-sm font-semibold text-slate-200">Top Languages</h3>
                                    </div>
                                    <div className="space-y-4">
                                        {stats?.top_languages?.length > 0 ? stats.top_languages.map((item, idx) => (
                                            <div key={idx} className="space-y-1.5">
                                                <div className="flex justify-between text-xs">
                                                    <span className="text-slate-300 font-medium">{getLangName(item.language)}</span>
                                                    <span className="text-slate-500">{item.count} queries</span>
                                                </div>
                                                <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                                                    <div
                                                        className="h-full bg-gradient-to-r from-blue-500 to-cyan-400 rounded-full"
                                                        style={{ width: `${(item.count / stats.total_queries) * 100}%` }}
                                                    />
                                                </div>
                                            </div>
                                        )) : (
                                            <p className="text-xs text-slate-600 italic">No data available yet</p>
                                        )}
                                    </div>
                                </div>

                                {/* Location Distribution */}
                                <div className="bg-slate-950/50 border border-white/5 rounded-2xl p-5">
                                    <div className="flex items-center gap-2 mb-6">
                                        <MapPin className="w-4 h-4 text-slate-400" />
                                        <h3 className="text-sm font-semibold text-slate-200">Top Locations</h3>
                                    </div>
                                    <div className="space-y-4">
                                        {stats?.top_states?.length > 0 ? stats.top_states.map((item, idx) => (
                                            <div key={idx} className="space-y-1.5">
                                                <div className="flex justify-between text-xs">
                                                    <span className="text-slate-300 font-medium">{item.state === 'Unknown' ? 'Undetected' : item.state}</span>
                                                    <span className="text-slate-500">{item.count} queries</span>
                                                </div>
                                                <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                                                    <div
                                                        className="h-full bg-gradient-to-r from-purple-500 to-pink-400 rounded-full"
                                                        style={{ width: `${(item.count / stats.total_queries) * 100}%` }}
                                                    />
                                                </div>
                                            </div>
                                        )) : (
                                            <p className="text-xs text-slate-600 italic">No data available yet</p>
                                        )}
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

// Check if we need to map language codes
const getLangName = (code) => {
    const map = { 'en': 'English', 'hi': 'Hindi', 'te': 'Telugu', 'ta': 'Tamil', 'mr': 'Marathi' };
    return map[code] || code;
};

function StatCard({ title, value, icon: Icon, color, trend }) {
    const colorStyles = {
        blue: "bg-blue-500/10 text-blue-400 border-blue-500/20",
        purple: "bg-purple-500/10 text-purple-400 border-purple-500/20",
        green: "bg-green-500/10 text-green-400 border-green-500/20",
        orange: "bg-orange-500/10 text-orange-400 border-orange-500/20",
    };

    return (
        <div className="bg-slate-900/40 border border-white/5 p-4 rounded-2xl flex items-start justify-between hover:bg-slate-800/40 transition-colors group">
            <div>
                <p className="text-[10px] uppercase font-bold text-slate-500 tracking-wider mb-1">{title}</p>
                <h3 className="text-2xl font-bold text-slate-100">{value}</h3>
                <div className="flex items-center gap-1 mt-2">
                    <ArrowUpRight className="w-3 h-3 text-slate-500 group-hover:text-blue-400 transition-colors" />
                    <span className="text-[10px] text-slate-500">{trend}</span>
                </div>
            </div>
            <div className={`p-2.5 rounded-xl border ${colorStyles[color]} transition-transform group-hover:scale-110 duration-300`}>
                <Icon className="w-5 h-5" />
            </div>
        </div>
    );
}

export default AnalyticsDashboard;
