import { useState } from 'react';
import { User, Sparkles, AlertCircle, Clock, Eye, Volume2, StopCircle } from 'lucide-react';
import { useTTS } from '../hooks/useTTS';

function ChatMessage({ message, onShowExplanation, showExplanationButton, language }) {
  const { type, content, timestamp, metadata } = message;

  // Prefer the language the message was actually written in, fallback to UI language
  const messageLanguage = metadata?.response_language || language;

  // Initialize TTS with the correct language for this specific message
  const { speak, stop, isSpeaking, supported } = useTTS(messageLanguage);

  const [isPlayingThis, setIsPlayingThis] = useState(false);

  const formatTime = (date) => {
    return new Date(date).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const handleSpeak = () => {
    if (isSpeaking && isPlayingThis) {
      stop();
      setIsPlayingThis(false);
    } else {
      // Explicitly pass the content and the correct language
      speak(content, messageLanguage);
      setIsPlayingThis(true);
    }
  };

  // Helper to render markdown content safely
  const renderContent = (text) => {
    if (!text) return null;

    return text.split('\n').map((line, idx) => {
      // Bold text
      const boldLine = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

      // Bullet points
      if (line.startsWith('- ') || line.startsWith('• ')) {
        return (
          <li key={idx} className="ml-4 list-disc"
            dangerouslySetInnerHTML={{ __html: boldLine.substring(2) }} />
        );
      }

      // Emoji headers or just empty lines
      if (line.trim() === '') return <br key={idx} />;

      return (
        <p key={idx} className="mt-1 first:mt-0"
          dangerouslySetInnerHTML={{ __html: boldLine }} />
      );
    });
  };

  if (type === 'user') {
    return (
      <div className="flex justify-end animate-in slide-in-from-right-5 duration-300">
        <div className="flex items-end gap-2 max-w-[85%] sm:max-w-[75%]">
          <div className="bg-gradient-to-br from-blue-600 to-indigo-600 rounded-2xl rounded-br-sm px-5 py-3.5 text-white shadow-lg shadow-blue-500/10 border border-blue-500/20">
            {message.image_base64 && (
              <img
                src={message.image_base64}
                alt="User attached"
                className="max-w-xs rounded-xl mb-3 object-cover shadow-sm border border-white/10"
              />
            )}
            <p className="text-[15px] leading-relaxed whitespace-pre-wrap">{content}</p>
            <div className="flex items-center justify-end gap-1 mt-1 opacity-60">
              <span className="text-[10px] font-medium">{formatTime(timestamp)}</span>
            </div>
          </div>
          <div className="w-8 h-8 rounded-full bg-slate-700/50 border border-white/5 flex items-center justify-center flex-shrink-0 shadow-sm">
            <User className="w-4 h-4 text-slate-300" />
          </div>
        </div>
      </div>
    );
  }

  if (type === 'error') {
    return (
      <div className="flex justify-start animate-in slide-in-from-left-5 duration-300">
        <div className="flex items-start gap-3 max-w-[85%]">
          <div className="w-8 h-8 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center justify-center flex-shrink-0">
            <AlertCircle className="w-4 h-4 text-red-400" />
          </div>
          <div className="bg-red-950/30 border border-red-500/20 rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm backdrop-blur-sm">
            <p className="text-sm text-red-300 leading-relaxed">{content}</p>
          </div>
        </div>
      </div>
    );
  }

  // Assistant message
  return (
    <div className="flex justify-start animate-in slide-in-from-left-5 duration-300 group">
      <div className="flex items-start gap-3 max-w-[95%] sm:max-w-[85%]">
        <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-blue-500 via-indigo-500 to-purple-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-indigo-500/20 ring-1 ring-white/10">
          <Sparkles className="w-4 h-4 text-white" />
        </div>

        <div className="space-y-2 w-full">
          <div className="relative bg-slate-800/40 border border-white/5 rounded-2xl rounded-tl-sm px-5 py-4 shadow-sm backdrop-blur-sm hover:bg-slate-800/60 transition-colors">
            {/* Subtle glow effect */}
            <div className="absolute inset-0 bg-gradient-to-b from-white/5 to-transparent rounded-2xl rounded-tl-sm pointer-events-none" />

            <div className="relative text-[15px] text-slate-200 leading-relaxed font-light tracking-wide/01">
              {renderContent(content)}
            </div>
          </div>

          {/* Metadata bar */}
          <div className="flex flex-wrap items-center gap-3 px-1 opacity-0 group-hover:opacity-100 transition-opacity duration-300 delay-75">
            {supported && (
              <button
                onClick={handleSpeak}
                className={`text-xs px-2.5 py-1 rounded-full border border-transparent hover:border-slate-700 hover:bg-slate-800/50 flex items-center gap-1.5 transition-all ${isSpeaking && isPlayingThis ? 'text-blue-400 bg-blue-500/10 border-blue-500/20 animate-pulse' : 'text-slate-500 hover:text-slate-200'
                  }`}
                title="Read aloud"
              >
                {isSpeaking && isPlayingThis ? <StopCircle className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5" />}
                <span className="font-medium">{isSpeaking && isPlayingThis ? 'Stop' : 'Listen'}</span>
              </button>
            )}

            {metadata?.detected_language && (
              <span className="text-[10px] bg-slate-800/50 px-2 py-0.5 rounded text-slate-500 border border-white/5">
                {metadata.detected_language} → {metadata.response_language}
              </span>
            )}

            {showExplanationButton && (
              <button
                onClick={onShowExplanation}
                className="text-xs px-2.5 py-1 rounded-full bg-blue-500/10 text-blue-400 hover:bg-blue-500/20 border border-blue-500/20 flex items-center gap-1.5 transition-colors ml-auto shadow-sm shadow-blue-500/5"
              >
                <Eye className="w-3.5 h-3.5" />
                <span className="font-medium">Explain Reasoning</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default ChatMessage;
