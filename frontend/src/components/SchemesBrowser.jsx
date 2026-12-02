import { useState, useEffect } from 'react';
import { Search, MapPin, Filter, ChevronRight, Heart, Bookmark } from 'lucide-react';
import { getSchemes } from '../services/api';
import SchemeDetailsModal from './SchemeDetailsModal';
import { useTranslation } from '../utils/translations';

export default function SchemesBrowser({ userLocation, language }) {
    const [schemes, setSchemes] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedScheme, setSelectedScheme] = useState(null);
    const [savedSchemes, setSavedSchemes] = useState([]);
    const [showSavedOnly, setShowSavedOnly] = useState(false);
    const [filters, setFilters] = useState({
        state: userLocation?.state || '',
        category: '',
        search: ''
    });

    const t = useTranslation(language);

    // Load saved schemes from localStorage on mount
    useEffect(() => {
        const saved = JSON.parse(localStorage.getItem('savedSchemes') || '[]');
        setSavedSchemes(saved);
    }, []);

    useEffect(() => {
        loadSchemes();
    }, [filters.state, filters.category]);

    const loadSchemes = async () => {
        setLoading(true);
        try {
            const data = await getSchemes({
                state: filters.state === 'All States' ? '' : filters.state,
                category: filters.category === 'All Categories' ? '' : filters.category
            });
            setSchemes(data.schemes || []);
        } catch (error) {
            console.error('Failed to load schemes:', error);
        } finally {
            setLoading(false);
        }
    };

    const toggleSave = (e, scheme) => {
        e.stopPropagation();
        let newSaved;
        if (savedSchemes.some(s => s.id === scheme.id)) {
            newSaved = savedSchemes.filter(s => s.id !== scheme.id);
        } else {
            newSaved = [...savedSchemes, scheme];
        }
        setSavedSchemes(newSaved);
        localStorage.setItem('savedSchemes', JSON.stringify(newSaved));
    };

    const filteredSchemes = (showSavedOnly ? savedSchemes : schemes).filter(scheme =>
        (scheme.scheme_name || scheme.name).toLowerCase().includes(filters.search.toLowerCase()) ||
        scheme.category.toLowerCase().includes(filters.search.toLowerCase())
    );

    const states = [t.allStates, 'Telangana', 'Andhra Pradesh', 'Karnataka', 'Maharashtra', 'Tamil Nadu', 'Central'];
    const categories = [t.allCategories, 'Agriculture', 'Women Welfare', 'Education', 'Healthcare', 'Social Security', 'Employment', 'Housing'];

    return (
        <div className="flex flex-col h-full bg-slate-900/50">
            {/* Filters Bar */}
            <div className="p-4 border-b border-white/10 bg-slate-900/60 backdrop-blur-md sticky top-0 z-10 space-y-4 shadow-lg shadow-black/20">
                {/* Search and Main Controls */}
                <div className="flex flex-col sm:flex-row items-center gap-3">
                    <div className="relative flex-1 w-full">
                        <Search className="absolute left-3 top-2.5 w-4 h-4 text-blue-300/70" />
                        <input
                            type="text"
                            placeholder={t.searchPlaceholder}
                            value={filters.search}
                            onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
                            className="w-full bg-slate-800/50 text-white pl-10 pr-4 py-2.5 rounded-xl border border-white/10 focus:border-blue-500/50 focus:bg-slate-800 focus:ring-1 focus:ring-blue-500/20 outline-none text-sm transition-all"
                        />
                    </div>

                    <div className="flex items-center gap-2 w-full sm:w-auto">
                        <button
                            onClick={() => setShowSavedOnly(!showSavedOnly)}
                            className={`p-2.5 rounded-xl border transition-all flex-1 sm:flex-none justify-center flex ${showSavedOnly
                                ? 'bg-pink-500/10 border-pink-500/50 text-pink-400 shadow-[0_0_15px_rgba(236,72,153,0.15)]'
                                : 'bg-slate-800/50 border-white/10 text-slate-400 hover:text-white hover:bg-slate-700/50'
                                }`}
                            title="View Saved Schemes"
                        >
                            <Bookmark className={`w-5 h-5 ${showSavedOnly ? 'fill-pink-400' : ''}`} />
                        </button>
                    </div>
                </div>

                {/* Dropdown Filters */}
                {!showSavedOnly && (
                    <div className="flex gap-3 overflow-x-auto pb-1 scrollbar-hide">
                        <select
                            value={filters.state}
                            onChange={(e) => setFilters(prev => ({ ...prev, state: e.target.value }))}
                            className="bg-slate-800/50 text-slate-200 px-4 py-2 rounded-xl border border-white/10 focus:border-blue-500/50 outline-none text-sm min-w-[140px] hover:bg-slate-700/50 transition-colors uppercase tracking-wide text-xs font-semibold cursor-pointer"
                        >
                            {states.map(state => (
                                <option key={state} value={state} className="bg-slate-900 text-slate-200">{state}</option>
                            ))}
                        </select>

                        <select
                            value={filters.category}
                            onChange={(e) => setFilters(prev => ({ ...prev, category: e.target.value }))}
                            className="bg-slate-800/50 text-slate-200 px-4 py-2 rounded-xl border border-white/10 focus:border-blue-500/50 outline-none text-sm min-w-[160px] hover:bg-slate-700/50 transition-colors uppercase tracking-wide text-xs font-semibold cursor-pointer"
                        >
                            {categories.map(category => (
                                <option key={category} value={category} className="bg-slate-900 text-slate-200">{category}</option>
                            ))}
                        </select>
                    </div>
                )}
            </div>

            {/* Schemes Grid */}
            <div className="flex-1 overflow-y-auto p-4 sm:p-6 scroll-smooth custom-scrollbar">
                {loading ? (
                    <div className="flex flex-col items-center justify-center h-60 gap-4">
                        <div className="relative">
                            <div className="w-12 h-12 rounded-full border-2 border-blue-500/30 border-t-blue-500 animate-spin"></div>
                            <div className="absolute inset-0 w-12 h-12 rounded-full border-2 border-purple-500/30 border-b-purple-500 animate-spin-reverse"></div>
                        </div>
                        <p className="text-slate-400 text-sm animate-pulse">Loading schemes...</p>
                    </div>
                ) : filteredSchemes.length === 0 ? (
                    <div className="text-center text-slate-500 mt-20 flex flex-col items-center">
                        <div className="w-16 h-16 rounded-full bg-slate-800/50 flex items-center justify-center mb-4">
                            <Filter className="w-8 h-8 opacity-40" />
                        </div>
                        <p className="text-lg font-medium text-slate-400">{showSavedOnly ? "No saved schemes yet." : t.noSchemesFound}</p>
                        <p className="text-sm mt-1">Try adjusting your filters.</p>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
                        {filteredSchemes.map((scheme) => {
                            const isSaved = savedSchemes.some(s => s.id === scheme.id);
                            const isCentral = scheme.state === 'Central';

                            return (
                                <div
                                    key={scheme.id}
                                    onClick={() => setSelectedScheme(scheme)}
                                    className="group relative bg-gradient-to-br from-slate-800/40 to-slate-900/40 backdrop-blur-sm border border-white/5 rounded-2xl p-5 
                                             hover:border-blue-500/30 hover:bg-slate-800/60 transition-all duration-300 cursor-pointer
                                             shadow-lg shadow-black/20 hover:shadow-blue-900/10 hover:-translate-y-1"
                                >
                                    {/* Decoration Glow */}
                                    <div className="absolute -inset-0.5 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl opacity-0 group-hover:opacity-10 transition-opacity duration-300 blur-md pointer-events-none" />

                                    <div className="relative z-10 flex flex-col h-full">
                                        <div className="flex justify-between items-start mb-3">
                                            <span className={`text-[10px] font-bold px-2.5 py-1 rounded-full border tracking-wide uppercase ${scheme.category.includes('Agriculture') ? 'bg-green-500/10 text-green-400 border-green-500/20' :
                                                    scheme.category.includes('Women') ? 'bg-pink-500/10 text-pink-400 border-pink-500/20' :
                                                        scheme.category.includes('Education') ? 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20' :
                                                            'bg-blue-500/10 text-blue-400 border-blue-500/20'
                                                }`}>
                                                {scheme.category}
                                            </span>
                                            <button
                                                onClick={(e) => toggleSave(e, scheme)}
                                                className={`p-2 rounded-full transition-all ${isSaved ? 'bg-pink-500/10 text-pink-500' : 'text-slate-500 hover:bg-slate-700 hover:text-white'
                                                    }`}
                                            >
                                                <Heart className={`w-4 h-4 transition-transform active:scale-90 ${isSaved ? 'fill-pink-500' : ''}`} />
                                            </button>
                                        </div>

                                        <h3 className="font-bold text-white text-lg mb-2 line-clamp-2 leading-snug group-hover:text-blue-300 transition-colors">
                                            {scheme.scheme_name || scheme.name}
                                        </h3>

                                        <p className="text-slate-400 text-xs mb-4 line-clamp-2 leading-relaxed">
                                            {scheme.description}
                                        </p>

                                        <div className="mt-auto pt-4 border-t border-white/5 flex items-center justify-between">
                                            <div className="flex items-center gap-1.5 text-xs font-medium">
                                                {isCentral ? (
                                                    <span className="flex items-center gap-1.5 text-amber-400 bg-amber-500/10 px-2 py-1 rounded-lg border border-amber-500/20">
                                                        <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" /> Central
                                                    </span>
                                                ) : (
                                                    <span className="flex items-center gap-1.5 text-slate-300 bg-slate-700/30 px-2 py-1 rounded-lg border border-white/5">
                                                        <MapPin className="w-3 h-3 text-slate-400" /> {scheme.state}
                                                    </span>
                                                )}
                                            </div>

                                            <span className="text-xs text-blue-400 font-medium flex items-center gap-1 group-hover:translate-x-1 transition-transform">
                                                {t.viewDetails} <ChevronRight className="w-3.5 h-3.5" />
                                            </span>
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                )}
            </div>

            {/* Scheme Details Modal */}
            {selectedScheme && (
                <SchemeDetailsModal
                    scheme={selectedScheme}
                    onClose={() => setSelectedScheme(null)}
                    language={language}
                />
            )}
        </div>
    );
}
