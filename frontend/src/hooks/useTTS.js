import { useState, useEffect, useCallback, useRef } from 'react';

export const useTTS = (language) => {
    const [isSpeaking, setIsSpeaking] = useState(false);
    const audioRef = useRef(null);

    // Initial check for browser capabilities (fallback)
    const supported = true; // We now support it via backend for everyone

    const speak = useCallback(async (text, lang = language, onEnd) => {
        if (!text) return;

        // Stop any currently playing audio
        if (audioRef.current) {
            audioRef.current.pause();
            audioRef.current = null;
        }

        setIsSpeaking(true);

        try {
            console.log("Requesting Cloud TTS for:", text.substring(0, 20) + "...", lang);

            // Call Backend TTS API
            const response = await fetch('/api/tts', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    language: lang || 'en'
                }),
            });

            if (!response.ok) {
                throw new Error('TTS API failed');
            }

            const data = await response.json();
            const audioUrl = data.audio_url; // relative path: /static/audio/...

            // Play Audio
            const audio = new Audio(audioUrl);
            audioRef.current = audio;

            audio.onended = () => {
                setIsSpeaking(false);
                if (onEnd) onEnd();
            };

            audio.onerror = (e) => {
                console.error("Audio Playback Error:", e);
                setIsSpeaking(false);
                if (onEnd) onEnd();
            };

            await audio.play();

        } catch (err) {
            console.error("Cloud TTS Failed, falling back to browser:", err);
            // Fallback to browser TTS if backend fails
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = lang === 'hi' ? 'hi-IN' : (lang === 'te' ? 'te-IN' : 'en-US');

            utterance.onend = () => {
                setIsSpeaking(false);
                if (onEnd) onEnd();
            };

            window.speechSynthesis.speak(utterance);
        }
    }, [language]);

    const stop = useCallback(() => {
        if (audioRef.current) {
            audioRef.current.pause();
            audioRef.current = null;
        }
        window.speechSynthesis.cancel();
        setIsSpeaking(false);
    }, []);

    return { speak, stop, isSpeaking, supported };
};
