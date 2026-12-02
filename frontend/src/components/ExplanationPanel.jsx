import {
  Brain,
  FileText,
  MapPin,
  CheckCircle,
  AlertTriangle,
  ChevronRight
} from 'lucide-react';

function ExplanationPanel({ explanation }) {
  if (!explanation) return null;

  const {
    reasoning_steps,
    sources_used,
    confidence_score,
    location_relevance,
    language_detected
  } = explanation;

  const getConfidenceColor = (score) => {
    if (score >= 0.8) return 'text-green-400 bg-green-400/10';
    if (score >= 0.6) return 'text-yellow-400 bg-yellow-400/10';
    return 'text-red-400 bg-red-400/10';
  };

  const getConfidenceLabel = (score) => {
    if (score >= 0.8) return 'High Confidence';
    if (score >= 0.6) return 'Medium Confidence';
    return 'Low Confidence';
  };

  return (
    <div className="ml-11 mt-2 space-y-3 animate-fadeIn">
      {/* Confidence Score */}
      <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-semibold shadow-sm border ${confidence_score >= 0.8 ? 'bg-green-500/10 text-green-400 border-green-500/20' :
        confidence_score >= 0.6 ? 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20' :
          'bg-red-500/10 text-red-400 border-red-500/20'
        }`}>
        {confidence_score >= 0.6 ? (
          <CheckCircle className="w-3.5 h-3.5" />
        ) : (
          <AlertTriangle className="w-3.5 h-3.5" />
        )}
        <span>{getConfidenceLabel(confidence_score)} ({Math.round(confidence_score * 100)}%)</span>
      </div>

      {/* Reasoning Steps */}
      {reasoning_steps && reasoning_steps.length > 0 && (
        <div className="bg-slate-900/40 border border-white/5 rounded-2xl p-5 shadow-inner backdrop-blur-sm group hover:bg-slate-900/60 transition-colors">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-1.5 bg-purple-500/10 rounded-lg group-hover:bg-purple-500/20 transition-colors">
              <Brain className="w-4 h-4 text-purple-400" />
            </div>
            <h4 className="text-sm font-semibold text-slate-200 tracking-wide">Reasoning Process</h4>
          </div>
          <div className="space-y-4">
            {reasoning_steps.map((step, idx) => (
              <div key={idx} className="flex gap-3 relative">
                {idx !== reasoning_steps.length - 1 && (
                  <div className="absolute left-[9.5px] top-6 bottom-[-16px] w-px bg-slate-800" />
                )}
                <div className="w-5 h-5 rounded-full bg-slate-800 border border-purple-500/30 flex items-center justify-center flex-shrink-0 z-10 shadow-sm shadow-purple-900/20">
                  <span className="text-[10px] font-bold text-purple-400">{step.step_number}</span>
                </div>
                <p className="text-sm text-slate-400 font-light leading-relaxed pt-0.5">{step.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Sources Used */}
      {sources_used && sources_used.length > 0 && (
        <div className="bg-slate-900/40 border border-white/5 rounded-2xl p-5 shadow-inner backdrop-blur-sm hover:bg-slate-900/60 transition-colors">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-1.5 bg-blue-500/10 rounded-lg">
              <FileText className="w-4 h-4 text-blue-400" />
            </div>
            <h4 className="text-sm font-semibold text-slate-200 tracking-wide">Sources Used ({sources_used.length})</h4>
          </div>
          <div className="space-y-3">
            {sources_used.map((source, idx) => {
              const isWebSource = source.source_name?.startsWith('[WEB]');
              const displayName = isWebSource ? source.source_name.replace('[WEB] ', '') : source.source_name;
              return (
                <div key={idx} className={`bg-slate-950/50 rounded-xl p-3 border transition-all ${isWebSource ? 'border-emerald-500/20 hover:border-emerald-500/30' : 'border-white/5 hover:border-blue-500/20'}`}>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      {isWebSource && (
                        <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/20">
                          🌐 Web
                        </span>
                      )}
                      <span className={`text-xs font-semibold ${isWebSource ? 'text-emerald-300' : 'text-blue-300'}`}>{displayName}</span>
                    </div>
                    <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full ${source.relevance_score >= 0.7 ? 'bg-green-500/10 text-green-400 border border-green-500/10' :
                      source.relevance_score >= 0.5 ? 'bg-yellow-500/10 text-yellow-400 border border-yellow-500/10' :
                        'bg-slate-700/50 text-slate-400'
                      }`}>
                      {Math.round(source.relevance_score * 100)}% match
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 line-clamp-2 leading-relaxed italic border-l-2 border-slate-700 pl-2">
                    "{source.content.substring(0, 150)}..."
                  </p>
                  {/* Web source: show URL link */}
                  {isWebSource && source.metadata?.url && (
                    <div className="flex items-center mt-2 pt-2 border-t border-white/5">
                      <a
                        href={source.metadata.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-[10px] text-emerald-400 hover:text-emerald-300 hover:underline flex items-center gap-1 truncate"
                      >
                        🔗 {source.metadata.url.substring(0, 60)}... <ChevronRight className="w-3 h-3" />
                      </a>
                    </div>
                  )}
                  {/* DB source: show state/category */}
                  {!isWebSource && source.metadata?.state && (
                    <div className="flex items-center justify-between mt-2 pt-2 border-t border-white/5">
                      <div className="flex items-center gap-1.5">
                        <MapPin className="w-3 h-3 text-slate-600" />
                        <span className="text-[10px] text-slate-500 font-medium tracking-wide uppercase">
                          {source.metadata.state} • {source.metadata.category}
                        </span>
                      </div>
                      {source.metadata?.official_link && (
                        <a
                          href={source.metadata.official_link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-[10px] text-blue-400 hover:text-blue-300 hover:underline flex items-center gap-1"
                        >
                          Official Site <ChevronRight className="w-3 h-3" />
                        </a>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Location Relevance */}
      {location_relevance && (
        <div className="bg-slate-900/40 border border-white/5 rounded-2xl p-5 shadow-inner backdrop-blur-sm">
          <div className="flex items-center gap-2 mb-2">
            <div className="p-1.5 bg-green-500/10 rounded-lg">
              <MapPin className="w-4 h-4 text-green-400" />
            </div>
            <h4 className="text-sm font-semibold text-slate-200 tracking-wide">Location Context</h4>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed font-light pl-9">{location_relevance}</p>
        </div>
      )}

      {/* Language Info */}
      {language_detected && (
        <div className="text-xs text-slate-500 flex items-center gap-1">
          <ChevronRight className="w-3 h-3" />
          Query language detected: {language_detected}
        </div>
      )}
    </div>
  );
}

export default ExplanationPanel;
