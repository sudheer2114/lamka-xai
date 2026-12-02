import { useState, useEffect } from 'react';
import { Mic, MicOff, Loader2 } from 'lucide-react';

export default function VoiceInput({ onTranscript, className = '' }) {
    const [isListening, setIsListening] = useState(false);
    const [isSupported, setIsSupported] = useState(true);
    const [recognition, setRecognition] = useState(null);

    useEffect(() => {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognizer = new SpeechRecognition();
            recognizer.continuous = false;
            recognizer.interimResults = false;
            recognizer.lang = 'en-US'; // Default to English, can be made dynamic

            recognizer.onstart = () => setIsListening(true);
            recognizer.onend = () => setIsListening(false);
            recognizer.onerror = (event) => {
                console.error('Speech recognition error', event.error);
                setIsListening(false);
            };
            recognizer.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                onTranscript(transcript);
            };

            setRecognition(recognizer);
        } else {
            setIsSupported(false);
        }
    }, [onTranscript]);

    const toggleListening = () => {
        if (!recognition) return;

        if (isListening) {
            recognition.stop();
        } else {
            recognition.start();
        }
    };

    if (!isSupported) return null;

    return (
        <button
            type="button"
            onClick={toggleListening}
            className={`p-2 rounded-full transition-all duration-200 group-focus-within:bg-white/5 ${isListening
                ? 'text-red-400 bg-red-500/10 animate-pulse'
                : 'text-slate-400 hover:text-white hover:bg-white/10'
                } ${className}`}
            title={isListening ? "Stop listening" : "Start voice input"}
        >
            {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
        </button>
    );
}
