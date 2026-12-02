import { X, Printer, ExternalLink, ChevronRight, CheckCircle2 } from 'lucide-react';
import { useTranslation } from '../utils/translations';

export default function SchemeDetailsModal({ scheme, onClose, language = 'en' }) {
    if (!scheme) return null;

    const t = useTranslation(language);

    const handlePrint = () => {
        window.print();
    };

    return (

        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-md animate-in fade-in duration-300">
            <div className="bg-slate-900/90 border border-white/10 w-full max-w-4xl max-h-[90vh] rounded-2xl shadow-2xl shadow-black/50 flex flex-col overflow-hidden animate-in zoom-in-95 slide-in-from-bottom-5 duration-300 relative">

                {/* Background Decoration */}
                <div className="absolute top-0 right-0 w-64 h-64 bg-blue-500/10 rounded-full blur-3xl pointer-events-none -translate-y-1/2 translate-x-1/3"></div>
                <div className="absolute bottom-0 left-0 w-64 h-64 bg-purple-500/10 rounded-full blur-3xl pointer-events-none translate-y-1/2 -translate-x-1/3"></div>

                {/* Header */}
                <div className="relative flex items-center justify-between p-6 border-b border-white/5 bg-white/5 backdrop-blur-sm z-10">
                    <div>
                        <div className="flex items-center gap-2 mb-2">
                            <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border tracking-wide uppercase ${scheme.category.includes('Agriculture') ? 'bg-green-500/10 text-green-400 border-green-500/20' :
                                scheme.category.includes('Women') ? 'bg-pink-500/10 text-pink-400 border-pink-500/20' :
                                    scheme.category.includes('Education') ? 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20' :
                                        'bg-blue-500/10 text-blue-400 border-blue-500/20'
                                }`}>
                                {scheme.category}
                            </span>
                            <span className="text-slate-500 text-xs">•</span>
                            <span className="text-xs font-medium text-slate-400 uppercase tracking-widest flex items-center gap-1">
                                {scheme.state}
                            </span>
                        </div>
                        <h2 className="text-2xl font-bold text-white leading-tight tracking-tight">{scheme.scheme_name || scheme.name}</h2>
                    </div>
                    <div className="flex items-center gap-2">
                        <button
                            onClick={handlePrint}
                            className="p-2.5 hover:bg-white/10 rounded-xl text-slate-400 hover:text-white transition-all border border-transparent hover:border-white/10"
                            title={t.print}
                        >
                            <Printer className="w-5 h-5" />
                        </button>
                        <button
                            onClick={onClose}
                            className="p-2.5 hover:bg-red-500/20 hover:text-red-400 rounded-xl text-slate-400 transition-all border border-transparent hover:border-red-500/20"
                            title={t.close}
                        >
                            <X className="w-5 h-5" />
                        </button>
                    </div>
                </div>

                {/* Content */}
                <div className="relative flex-1 overflow-y-auto p-6 sm:p-8 scroll-smooth printable-content z-10 custom-scrollbar">
                    <div className="space-y-8 max-w-4xl mx-auto">

                        {/* Description */}
                        <section className="animate-in slide-in-from-bottom-2 duration-500 delay-75">
                            <p className="text-slate-300 text-lg leading-relaxed font-light">{scheme.description}</p>
                        </section>

                        <div className="grid md:grid-cols-2 gap-6">
                            {/* Eligibility */}
                            <section className="bg-slate-800/40 rounded-2xl p-6 border border-white/5 shadow-inner hover:border-blue-500/30 transition-colors animate-in slide-in-from-bottom-4 duration-500 delay-150">
                                <h3 className="text-lg font-semibold text-white mb-5 flex items-center gap-3 border-b border-white/5 pb-3">
                                    <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex items-center justify-center text-blue-400">
                                        <CheckCircle2 className="w-5 h-5" />
                                    </div>
                                    {t.eligibility}
                                </h3>
                                <ul className="space-y-4">
                                    {Array.isArray(scheme.eligibility) ? scheme.eligibility.map((item, idx) => (
                                        <li key={idx} className="flex items-start gap-3.5 text-slate-300">
                                            <div className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-2 flex-shrink-0 shadow-[0_0_8px_rgba(59,130,246,0.5)]" />
                                            <span className="leading-relaxed text-sm">{item}</span>
                                        </li>
                                    )) : (
                                        <p className="text-slate-300">{scheme.eligibility}</p>
                                    )}
                                </ul>
                            </section>

                            {/* Benefits */}
                            <section className="bg-slate-800/40 rounded-2xl p-6 border border-white/5 shadow-inner hover:border-green-500/30 transition-colors animate-in slide-in-from-bottom-4 duration-500 delay-200">
                                <h3 className="text-lg font-semibold text-white mb-5 flex items-center gap-3 border-b border-white/5 pb-3">
                                    <div className="w-8 h-8 rounded-lg bg-green-500/20 flex items-center justify-center text-green-400">
                                        <ChevronRight className="w-5 h-5" />
                                    </div>
                                    {t.benefits}
                                </h3>
                                <ul className="space-y-4">
                                    {Array.isArray(scheme.benefits) ? scheme.benefits.map((item, idx) => (
                                        <li key={idx} className="flex items-start gap-3.5 text-slate-300">
                                            <div className="w-1.5 h-1.5 rounded-full bg-green-500 mt-2 flex-shrink-0 shadow-[0_0_8px_rgba(34,197,94,0.5)]" />
                                            <span className="leading-relaxed text-sm">{item}</span>
                                        </li>
                                    )) : (
                                        <p className="text-slate-300">{scheme.benefits}</p>
                                    )}
                                </ul>
                            </section>
                        </div>

                        <div className="grid md:grid-cols-2 gap-6">
                            {/* Documents */}
                            <section className="bg-gradient-to-br from-slate-800/40 to-slate-900/40 rounded-2xl p-6 border border-white/5 animate-in slide-in-from-bottom-4 duration-500 delay-300">
                                <h3 className="text-base font-semibold text-white mb-4 uppercase tracking-wider text-slate-400 flex items-center gap-2">
                                    <span className="w-1 h-4 bg-purple-500 rounded-full"></span> {t.documents}
                                </h3>
                                <div className="space-y-3">
                                    {Array.isArray(scheme.documents_required) ? scheme.documents_required.map((item, idx) => (
                                        <div key={idx} className="flex items-center gap-3 text-slate-300 text-sm bg-slate-900/30 px-3 py-2 rounded-lg border border-white/5">
                                            <div className="w-1.5 h-1.5 bg-purple-400 rounded-full shadow-[0_0_5px_rgba(192,132,252,0.5)]" />
                                            <span>{item}</span>
                                        </div>
                                    )) : (
                                        <p className="text-slate-300 text-sm">{scheme.documents_required}</p>
                                    )}
                                </div>
                            </section>

                            {/* How to Apply */}
                            <section className="bg-gradient-to-br from-slate-800/40 to-slate-900/40 rounded-2xl p-6 border border-white/5 animate-in slide-in-from-bottom-4 duration-500 delay-300">
                                <h3 className="text-base font-semibold text-white mb-4 uppercase tracking-wider text-slate-400 flex items-center gap-2">
                                    <span className="w-1 h-4 bg-orange-500 rounded-full"></span> {t.howToApply}
                                </h3>
                                <div className="bg-slate-900/30 rounded-xl p-4 border border-white/5 h-full">
                                    <p className="text-slate-300 text-sm whitespace-pre-line leading-relaxed font-light">
                                        {scheme.how_to_apply}
                                    </p>
                                </div>
                            </section>
                        </div>
                    </div>
                </div>

                {/* Footer */}
                <div className="p-4 sm:p-6 border-t border-white/5 bg-slate-900/50 backdrop-blur-sm z-10 flex justify-end">
                    {scheme.official_link && (
                        <a
                            href={scheme.official_link}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex items-center gap-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl transition-all text-sm font-semibold shadow-lg shadow-blue-500/25 hover:shadow-blue-500/40 hover:-translate-y-0.5 active:translate-y-0"
                        >
                            {t.officialLink} <ExternalLink className="w-4 h-4" />
                        </a>
                    )}
                </div>
            </div>
        </div>
    );
}
