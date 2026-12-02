import { useState } from 'react';
import { Globe, ChevronDown, Check } from 'lucide-react';

const languages = [
  { code: null, label: 'Auto-detect', flag: '🌐' },
  { code: 'en', label: 'English', flag: '🇬🇧' },
  { code: 'hi', label: 'हिन्दी', flag: '🇮🇳' },
  { code: 'te', label: 'తెలుగు', flag: '🇮🇳' },
];

function LanguageSelector({ selected, onChange }) {
  const [isOpen, setIsOpen] = useState(false);

  const selectedLang = languages.find(l => l.code === selected) || languages[0];

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-1.5 text-xs text-slate-400 bg-slate-800/50 
                   px-2.5 py-1.5 rounded-lg hover:bg-slate-700/50 transition-colors"
      >
        <span>{selectedLang.flag}</span>
        <span className="hidden sm:inline">{selectedLang.label}</span>
        <ChevronDown className={`w-3 h-3 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {isOpen && (
        <>
          <div 
            className="fixed inset-0 z-40" 
            onClick={() => setIsOpen(false)} 
          />
          <div className="absolute right-0 mt-2 w-40 bg-slate-800 border border-slate-700 
                         rounded-lg shadow-xl z-50 overflow-hidden">
            {languages.map((lang) => (
              <button
                key={lang.code || 'auto'}
                onClick={() => {
                  onChange(lang.code);
                  setIsOpen(false);
                }}
                className={`w-full flex items-center gap-2 px-3 py-2 text-left text-sm
                           hover:bg-slate-700/50 transition-colors
                           ${selected === lang.code ? 'bg-slate-700/30 text-white' : 'text-slate-300'}`}
              >
                <span>{lang.flag}</span>
                <span className="flex-1">{lang.label}</span>
                {selected === lang.code && (
                  <Check className="w-3.5 h-3.5 text-blue-400" />
                )}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

export default LanguageSelector;
