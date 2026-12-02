import { useState, useEffect, useRef } from 'react';
import {
  Send,
  Sparkles,
  Globe,
  Lightbulb,
  MessageSquare,
  List,
  Paperclip,
  X
} from 'lucide-react';
import { sendQuery, detectLocation, getHealth } from './services/api';
import ChatMessage from './components/ChatMessage';
import LocationDisplay from './components/LocationDisplay';
import ExplanationPanel from './components/ExplanationPanel';
import LanguageSelector from './components/LanguageSelector';
import AnalyticsDashboard from './components/AnalyticsDashboard'; // New import
import SchemesBrowser from './components/SchemesBrowser'; // New import
import VoiceInput from './components/VoiceInput'; // New import
import { BarChart3 } from 'lucide-react'; // Added Icon
import VoiceAssistant from './components/VoiceAssistant'; // Phase 5
import { useSpeechRecognition } from './hooks/useSpeechRecognition';
import { useTTS } from './hooks/useTTS';
import { Headphones } from 'lucide-react';

function App() {
  const [activeTab, setActiveTab] = useState('chat'); // 'chat' or 'schemes'
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [location, setLocation] = useState(null);
  const [selectedLanguage, setSelectedLanguage] = useState(null);
  const [showExplanation, setShowExplanation] = useState(null);
  const [systemStatus, setSystemStatus] = useState('checking');

  // Phase 5: Voice Assistant State
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const [voiceState, setVoiceState] = useState('idle'); // 'idle', 'listening', 'processing', 'speaking'
  const { isListening, transcript, startListening, stopListening, isSupported: isSpeechSupported } = useSpeechRecognition();
  const { speak, stop: stopSpeaking, isSpeaking: isTTSSpeaking } = useTTS(selectedLanguage);

  // Phase 6: Analytics State
  const [showAnalytics, setShowAnalytics] = useState(false);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const fileInputRef = useRef(null);

  // Phase 12: Vision State
  const [imageAttachment, setImageAttachment] = useState(null);

  // Initial setup
  useEffect(() => {
    const initialize = async () => {
      // Check system health
      const health = await getHealth();
      setSystemStatus(health?.status === 'healthy' ? 'online' : 'offline');

      // Detect location
      const locationData = await detectLocation();
      if (locationData?.location) {
        setLocation(locationData.location);
      }

      // Add welcome message
      setMessages([{
        id: 'welcome',
        type: 'assistant',
        content: getWelcomeMessage(),
        timestamp: new Date(),
      }]);
    };

    initialize();
  }, []);

  // Auto scroll to bottom when new messages arrive
  useEffect(() => {
    if (activeTab === 'chat') {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, activeTab]);

  // Phase 5: Voice Assistant Loop
  useEffect(() => {
    if (isVoiceMode) {
      if (isListening) setVoiceState('listening');
      else if (isTTSSpeaking) setVoiceState('speaking');
      // processing is set manually during fetch
    }
  }, [isListening, isTTSSpeaking, isVoiceMode]);

  // Handle auto-submit when listening ends in Voice Mode
  useEffect(() => {
    if (isVoiceMode && !isListening && transcript) {
      handleVoiceSubmit(transcript);
    }
  }, [isListening, isVoiceMode, transcript]);

  // Helper: Build chat history from messages state for multi-turn memory
  const buildChatHistory = (currentMessages) => {
    return currentMessages
      .filter(m => m.type === 'user' || m.type === 'assistant')
      .slice(-10) // Last 10 messages
      .map(m => ({
        role: m.type === 'user' ? 'user' : 'assistant',
        content: m.content,
      }));
  };

  const handleVoiceSubmit = async (text) => {
    setVoiceState('processing');
    setInput(text); // Visual feedback

    // Add user message
    const userMessage = {
      id: `user-${Date.now()}`,
      type: 'user',
      content: text,
      timestamp: new Date(),
    };
    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);

    try {
      const response = await sendQuery({
        query: text,
        location: location,
        language_preference: selectedLanguage,
        include_explanation: true,
        chat_history: buildChatHistory(messages),
      });

      const assistantMessage = {
        id: `assistant-${Date.now()}`,
        type: 'assistant',
        content: response.answer,
        timestamp: new Date(response.timestamp),
        metadata: {
          detected_language: response.detected_language,
          response_language: response.response_language,
          processing_time: response.processing_time_ms,
          location: response.location_context,
          explanation: response.explanation,
        },
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Speak response and loop back to listening
      if (isVoiceMode) {
        setVoiceState('speaking');

        // Determine correct TTS language code
        // Simple mapping: 'hi' -> 'hi-IN', 'te' -> 'te-IN', 'en' -> 'en-US'
        const responseLang = response.response_language || 'en';

        // Small delay to ensure state updates
        setTimeout(() => {
          speak(response.answer, responseLang, () => {
            // Callback when speaking confirms finished
            if (isVoiceMode) {
              setVoiceState('listening');
              // Map back to full locale for SpeechRecognition
              const nextListenLang = responseLang.startsWith('hi') ? 'hi-IN' :
                (responseLang.startsWith('te') ? 'te-IN' : 'en-US');
              startListening(nextListenLang);
            }
          });
        }, 500);
      }

    } catch (error) {
      console.error(error);
      setVoiceState('idle');
      const errorMessage = {
        id: `error-${Date.now()}`,
        type: 'error',
        content: "Sorry, I couldn't process that. Please try again.",
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);

      // If error, maybe prompt again?
      if (isVoiceMode) {
        speak("I'm sorry, I encountered an error. Please try again.", 'en', () => {
          setVoiceState('listening');
          startListening('en-US');
        });
      }
    }
  };

  const toggleVoiceMode = () => {
    if (isVoiceMode) {
      setIsVoiceMode(false);
      stopListening();
      stopSpeaking();
      setVoiceState('idle');
    } else {
      setIsVoiceMode(true);
      setActiveTab('chat');
      setVoiceState('listening');

      // Map initial language
      const initialLang = selectedLanguage === 'hi' ? 'hi-IN' :
        (selectedLanguage === 'te' ? 'te-IN' : 'en-US');
      startListening(initialLang);
    }
  };

  const getWelcomeMessage = () => {
    return `👋 **Welcome to LAMKA-XAI!**

I'm your Location-Aware Multilingual Knowledge Assistant. I can help you with:

🏛️ **Government Schemes** - PM Kisan, Ayushman Bharat, State schemes
📍 **Location-Aware** - Information relevant to your location
🌐 **Multilingual** - Ask in English, हिन्दी, or తెలుగు
🔍 **Explainable AI** - See my reasoning and sources

**Try asking:**
- "What is Rythu Bandhu scheme?"
- "రైతు బంధు పథకం గురించి చెప్పండి"
- "PM Kisan के लिए कौन पात्र है?"`;
  };

  const handleSubmit = async (e) => {
    e?.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = {
      id: `user-${Date.now()}`,
      type: 'user',
      content: input.trim(),
      timestamp: new Date(),
      image_base64: imageAttachment,
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setImageAttachment(null);
    setIsLoading(true);

    try {
      const response = await sendQuery({
        query: userMessage.content,
        location: location,
        language_preference: selectedLanguage,
        include_explanation: true,
        image_base64: userMessage.image_base64,
        chat_history: buildChatHistory(messages),
      });

      const assistantMessage = {
        id: `assistant-${Date.now()}`,
        type: 'assistant',
        content: response.answer,
        timestamp: new Date(response.timestamp),
        metadata: {
          detected_language: response.detected_language,
          response_language: response.response_language,
          processing_time: response.processing_time_ms,
          location: response.location_context,
          explanation: response.explanation,
        },
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage = {
        id: `error-${Date.now()}`,
        type: 'error',
        content: error.detail || 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      // Focus input after response
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const handleVoiceTranscript = (transcript) => {
    setInput(transcript);
    // Optional: auto-submit
    // handleSubmit(); 
  };

  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (!file.type.startsWith('image/')) {
        alert('Please select an image file.');
        return;
      }
      const reader = new FileReader();
      reader.onload = (event) => {
        setImageAttachment(event.target.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const removeImage = () => {
    setImageAttachment(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleExampleClick = (example) => {
    setInput(example);
    inputRef.current?.focus();
  };

  const examples = [
    "What is PM Kisan Samman Nidhi?",
    "రైతు బంధు పథకం అర్హత ఏమిటి?",
    "आयुष्मान भारत योजना के फायदे",
    "How to apply for Kalyana Lakshmi?",
  ];

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col font-sans text-slate-200">
      {/* Header */}
      <header className="fixed top-0 left-0 right-0 z-50 px-4 py-3 bg-slate-900/60 backdrop-blur-xl border-b border-white/5 transition-all duration-300">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="relative group">
              <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl blur opacity-25 group-hover:opacity-50 transition duration-500"></div>
              <div className="relative w-10 h-10 rounded-xl bg-gradient-to-br from-slate-800 to-slate-900 border border-white/10 flex items-center justify-center shadow-inner">
                <Sparkles className="w-5 h-5 text-blue-400 group-hover:text-purple-400 transition-colors duration-300" />
              </div>
            </div>
            <div>
              <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400 tracking-tight">
                LAMKA-XAI
              </h1>
              <p className="text-[10px] text-blue-400/80 uppercase tracking-widest font-semibold ml-0.5">Knowledge Assistant</p>
            </div>
          </div>

          {/* Navigation Tabs (Desktop) */}
          <div className="hidden md:flex bg-slate-950/40 p-1.5 rounded-full border border-white/5 backdrop-blur-md shadow-inner">
            <button
              onClick={() => setActiveTab('chat')}
              className={`px-5 py-2 rounded-full text-xs font-semibold transition-all duration-300 flex items-center gap-2 ${activeTab === 'chat'
                ? 'bg-gradient-to-r from-blue-600/90 to-blue-500/90 text-white shadow-lg shadow-blue-500/20'
                : 'text-slate-400 hover:text-white hover:bg-white/5'
                }`}
            >
              <MessageSquare className="w-3.5 h-3.5" /> Chat
            </button>
            <button
              onClick={() => setActiveTab('schemes')}
              className={`px-5 py-2 rounded-full text-xs font-semibold transition-all duration-300 flex items-center gap-2 ${activeTab === 'schemes'
                ? 'bg-gradient-to-r from-purple-600/90 to-purple-500/90 text-white shadow-lg shadow-purple-500/20'
                : 'text-slate-400 hover:text-white hover:bg-white/5'
                }`}
            >
              <List className="w-3.5 h-3.5" /> Schemes
            </button>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowAnalytics(true)}
              className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg text-[10px] font-bold bg-slate-800/50 hover:bg-slate-800 border border-white/5 text-slate-400 hover:text-blue-300 transition-all"
              title="View Analytics"
            >
              <BarChart3 className="w-3.5 h-3.5" />
              <span className="hidden lg:inline">STATS</span>
            </button>

            <div className="hidden sm:block">
              <LocationDisplay location={location} />
            </div>
            <LanguageSelector
              selected={selectedLanguage}
              onChange={setSelectedLanguage}
            />
            <div className={`hidden sm:flex items-center gap-2 text-[10px] font-bold px-3 py-1.5 rounded-full bg-slate-900/50 border border-white/5 shadow-inner ${systemStatus === 'online' ? 'text-green-400' :
              systemStatus === 'offline' ? 'text-red-400' : 'text-yellow-400'
              }`}>
              <div className={`w-1.5 h-1.5 rounded-full ${systemStatus === 'online' ? 'bg-green-400 shadow-[0_0_8px_rgba(74,222,128,0.5)]' :
                systemStatus === 'offline' ? 'bg-red-400' : 'bg-yellow-400'
                } animate-pulse`} />
              {systemStatus === 'online' ? 'ONLINE' :
                systemStatus === 'offline' ? 'OFFLINE' : 'CHECKING'}
            </div>
          </div>
        </div>

        {/* Mobile Navigation Tabs */}
        <div className="md:hidden flex mt-3 bg-slate-900/50 p-1 rounded-xl border border-white/5">
          <button
            onClick={() => setActiveTab('chat')}
            className={`flex-1 py-2 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-2 ${activeTab === 'chat'
              ? 'bg-slate-800 text-white shadow-sm border border-white/5'
              : 'text-slate-500 hover:text-slate-300'
              }`}
          >
            <MessageSquare className="w-3.5 h-3.5" /> Chat
          </button>
          <button
            onClick={() => setActiveTab('schemes')}
            className={`flex-1 py-2 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-2 ${activeTab === 'schemes'
              ? 'bg-slate-800 text-white shadow-sm border border-white/5'
              : 'text-slate-500 hover:text-slate-300'
              }`}
          >
            <List className="w-3.5 h-3.5" /> Schemes
          </button>
          <button
            onClick={() => setShowAnalytics(true)}
            className="flex-1 py-2 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-2 text-slate-500 hover:text-slate-300"
          >
            <BarChart3 className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => setActiveTab('schemes')}
            className={`flex-1 py-2 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-2 ${activeTab === 'schemes'
              ? 'bg-slate-800 text-white shadow-sm border border-white/5'
              : 'text-slate-500 hover:text-slate-300'
              }`}
          >
            <List className="w-3.5 h-3.5" /> Schemes
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 overflow-hidden relative flex flex-col pt-[88px] md:pt-[76px]">
        {activeTab === 'chat' ? (
          <>
            <div className="flex-1 overflow-y-auto px-4 py-8 scroll-smooth custom-scrollbar">
              <div className="max-w-4xl mx-auto space-y-8">
                {messages.map((message) => (
                  <div key={message.id}>
                    <ChatMessage
                      message={message}
                      onShowExplanation={() => setShowExplanation(
                        showExplanation === message.id ? null : message.id
                      )}
                      showExplanationButton={message.type === 'assistant' && message.metadata?.explanation}
                    />
                    {showExplanation === message.id && message.metadata?.explanation && (
                      <ExplanationPanel explanation={message.metadata.explanation} />
                    )}
                  </div>
                ))}

                {isLoading && (
                  <div className="flex items-center gap-4 px-4 py-2 opacity-80">
                    <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-blue-500/20 flex items-center justify-center">
                      <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin"></div>
                    </div>
                    <div className="flex flex-col gap-1">
                      <span className="text-sm text-slate-300 font-medium animate-pulse">Analyzing query...</span>
                      <span className="text-xs text-slate-500">Searching through {location?.state || 'central'} databases</span>
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>
            </div>

            {/* Example Queries */}
            {messages.length <= 1 && (
              <div className="px-4 pb-6 hidden md:block">
                <div className="max-w-4xl mx-auto">
                  <p className="text-xs text-slate-500 mb-3 flex items-center gap-1.5 font-bold uppercase tracking-widest pl-2">
                    <Lightbulb className="w-3.5 h-3.5 text-yellow-500/70" /> Suggested Queries
                  </p>
                  <div className="flex flex-wrap gap-2.5">
                    {examples.map((example, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleExampleClick(example)}
                        className="text-xs px-4 py-2 rounded-xl bg-slate-800/40 hover:bg-slate-700/60 
                                 text-slate-400 hover:text-blue-300 transition-all duration-300 border border-white/5 hover:border-blue-500/20 hover:shadow-lg hover:shadow-blue-500/5 hover:-translate-y-0.5"
                      >
                        {example}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Input Area */}
            <footer className="w-full px-4 pb-6 pt-2 z-20">
              <div className="max-w-4xl mx-auto relative">
                <div className="absolute inset-0 bg-gradient-to-t from-slate-900 via-slate-900/0 to-transparent -top-10 pointer-events-none" />

                <form onSubmit={handleSubmit} className="relative z-10">
                  <div className="relative flex items-center gap-2 bg-slate-900/60 backdrop-blur-xl rounded-[24px] p-2 border border-white/10 focus-within:border-blue-500/40 focus-within:ring-2 focus-within:ring-blue-500/10 transition-all duration-300 shadow-2xl shadow-black/40 group">

                    {/* Image Attachment Preview */}
                    {imageAttachment && (
                      <div className="absolute -top-24 left-4 bg-slate-800 border border-white/10 rounded-xl p-2 shadow-xl shadow-black/50 z-50">
                        <div className="relative">
                          <img src={imageAttachment} alt="Attachment preview" className="h-16 w-16 object-cover rounded-lg" />
                          <button
                            type="button"
                            onClick={removeImage}
                            className="absolute -top-2 -right-2 w-5 h-5 bg-slate-700 hover:bg-slate-600 rounded-full flex items-center justify-center border border-white/10 text-white transition-colors"
                          >
                            <X className="w-3 h-3" />
                          </button>
                        </div>
                      </div>
                    )}

                    <input
                      type="file"
                      accept="image/*"
                      style={{ display: 'none' }}
                      ref={fileInputRef}
                      onChange={handleImageSelect}
                    />

                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      className="w-10 h-10 flex items-center justify-center rounded-full bg-slate-800/50 text-slate-400 focus:outline-none hover:text-blue-400 hover:bg-slate-700/50 transition-colors"
                      title="Attach Image"
                    >
                      <Paperclip className="w-5 h-5" />
                    </button>

                    <input
                      ref={inputRef}
                      type="text"
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      placeholder="Ask anything about government schemes..."
                      className="flex-1 bg-transparent text-white placeholder-slate-500 outline-none text-[15px] px-2"
                      disabled={isLoading}
                    />

                    {/* Voice Input Button */}
                    <VoiceInput onTranscript={handleVoiceTranscript} />

                    <button
                      type="submit"
                      disabled={!input.trim() || isLoading}
                      className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-600 to-purple-600 
                                 text-white disabled:opacity-50 disabled:cursor-not-allowed
                                 hover:shadow-lg hover:shadow-blue-500/25 active:scale-95 transition-all flex items-center justify-center"
                    >
                      <Send className="w-4 h-4 ml-0.5" />
                    </button>
                  </div>
                  <p className="text-[10px] text-slate-600 text-center mt-3 font-medium tracking-wide">
                    AI can make mistakes. Please verify information from official sources.
                  </p>
                </form>
              </div>
            </footer>
          </>
        ) : (
          <SchemesBrowser userLocation={location} />
        )}

        {/* Voice Assistant Overlay */}
        <VoiceAssistant
          isOpen={isVoiceMode}
          onClose={toggleVoiceMode}
          onMinimize={() => { /* Optional: Implement minimize */ }}
          isMinimized={false}
          state={voiceState}
          transcript={transcript || (voiceState === 'speaking' ? messages[messages.length - 1]?.content : '')}
          response={messages[messages.length - 1]?.type === 'assistant' ? messages[messages.length - 1]?.content : ''}
          onStartListening={() => startListening(selectedLanguage)}
          onStopListening={stopListening}
        />

        {/* Analytics Dashboard Overlay */}
        <AnalyticsDashboard
          isOpen={showAnalytics}
          onClose={() => setShowAnalytics(false)}
        />

        {/* FAB for Voice Mode */}
        {isSpeechSupported && !isVoiceMode && (
          <button
            onClick={toggleVoiceMode}
            className="fixed bottom-6 right-6 p-4 rounded-full bg-gradient-to-r from-pink-500 to-rose-600 text-white shadow-lg shadow-pink-500/30 hover:scale-110 transition-transform z-40"
          >
            <Headphones className="w-6 h-6" />
          </button>
        )}
      </main>
    </div>
  );
}

export default App;

