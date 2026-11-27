import { useCallback, useEffect, useRef, useState } from "react";

const SPEECH_LOCALE = {
  en: "en-IN",
  hi: "hi-IN",
  te: "te-IN",
};

export function useSpeech(language = "en", micErrorMsg = "Could not hear you, please try again") {
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speechError, setSpeechError] = useState("");
  const recognitionRef = useRef(null);

  const SpeechRecognition =
    typeof window !== "undefined"
      ? window.SpeechRecognition || window.webkitSpeechRecognition
      : null;

  const speechSupported = Boolean(SpeechRecognition);
  const ttsSupported = typeof window !== "undefined" && Boolean(window.speechSynthesis);

  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // Ignore stop errors when recognition already ended
      }
    }
    setIsListening(false);
  }, []);

  const startListening = useCallback(
    (onTranscript) => {
      setSpeechError("");
      if (!SpeechRecognition) {
        setSpeechError(micErrorMsg);
        return;
      }

      stopListening();

      const recognition = new SpeechRecognition();
      recognition.lang = SPEECH_LOCALE[language] || "en-IN";
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;

      recognition.onstart = () => {
        setIsListening(true);
      };

      recognition.onresult = (event) => {
        const transcript = event.results?.[0]?.[0]?.transcript || "";
        setIsListening(false);
        if (transcript.trim()) {
          onTranscript(transcript.trim());
        } else {
          setSpeechError(micErrorMsg);
        }
      };

      recognition.onerror = () => {
        setIsListening(false);
        setSpeechError(micErrorMsg);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
      try {
        recognition.start();
      } catch {
        setIsListening(false);
        setSpeechError(micErrorMsg);
      }
    },
    [SpeechRecognition, language, micErrorMsg, stopListening]
  );

  const stopSpeaking = useCallback(() => {
    if (ttsSupported) {
      window.speechSynthesis.cancel();
    }
    setIsSpeaking(false);
  }, [ttsSupported]);

  const speak = useCallback(
    (text) => {
      if (!ttsSupported || !text) return;
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = SPEECH_LOCALE[language] || "en-IN";
      utterance.rate = 0.95;
      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      utterance.onerror = () => setIsSpeaking(false);
      setIsSpeaking(true);
      window.speechSynthesis.speak(utterance);
    },
    [language, ttsSupported]
  );

  useEffect(() => {
    return () => {
      stopListening();
      stopSpeaking();
    };
  }, [stopListening, stopSpeaking]);

  return {
    speechSupported,
    ttsSupported,
    isListening,
    isSpeaking,
    speechError,
    setSpeechError,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
  };
}
