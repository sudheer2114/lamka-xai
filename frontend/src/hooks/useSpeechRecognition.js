import { useState, useEffect, useCallback, useRef } from 'react';

export const useSpeechRecognition = () => {
    const [isListening, setIsListening] = useState(false);
    const [transcript, setTranscript] = useState('');
    const [isSupported, setIsSupported] = useState(true);
    const recognitionRef = useRef(null);

    useEffect(() => {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognizer = new SpeechRecognition();
            recognizer.continuous = false; // We want one query at a time
            recognizer.interimResults = true;
            recognizer.lang = 'en-US'; // Default

            recognizer.onstart = () => {
                setIsListening(true);
                setTranscript(''); // Clear old transcript on start
            };

            recognizer.onend = () => {
                setIsListening(false);
            };

            recognizer.onerror = (event) => {
                console.error('Speech recognition error', event.error);
                setIsListening(false);
            };

            recognizer.onresult = (event) => {
                const results = event.results;
                // Get the latest result
                const latestResult = results[results.length - 1];

                if (latestResult.isFinal) {
                    const finalTranscript = latestResult[0].transcript;
                    setTranscript(finalTranscript);
                    // Depending on logic, we might stop here or rely on the parent to stop
                    // For now, we update state, App.jsx effect handles submission
                } else {
                    // Interim results
                    const interimTranscript = latestResult[0].transcript;
                    // Optional: Could update a separate 'interim' state for live feedback
                }
            };

            recognizer.onnomatch = () => {
                console.log("No match found for speech.");
                // Could optionally restart or notify user
            };

            recognitionRef.current = recognizer;
        } else {
            setIsSupported(false);
        }
    }, []);

    const startListening = useCallback((lang = 'en-US') => {
        if (recognitionRef.current && !isListening) {
            try {
                recognitionRef.current.lang = lang;
                recognitionRef.current.start();
                setTranscript('');
            } catch (e) {
                console.error("Start error:", e);
            }
        }
    }, [isListening]);

    const stopListening = useCallback(() => {
        if (recognitionRef.current && isListening) {
            recognitionRef.current.stop();
        }
    }, [isListening]);

    return {
        isListening,
        transcript,
        startListening,
        stopListening,
        isSupported,
        recognition: recognitionRef.current
    };
};
