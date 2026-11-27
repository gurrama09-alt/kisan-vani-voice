import { useCallback, useEffect, useState } from "react";
import { AlertTriangle } from "lucide-react";

import en from "./i18n/en.json";
import hi from "./i18n/hi.json";
import te from "./i18n/te.json";
import { useSpeech } from "./hooks/useSpeech";
import HeaderBadges from "./components/HeaderBadges";
import LanguageSelector from "./components/LanguageSelector";
import VoiceInput from "./components/VoiceInput";
import AnswerCard from "./components/AnswerCard";
import CompareMarkets from "./components/CompareMarkets";
import HistoryPanel from "./components/HistoryPanel";

const TRANSLATIONS = { en, hi, te };

export default function App() {
  const [language, setLanguage] = useState("en");
  const t = TRANSLATIONS[language] || en;

  const [health, setHealth] = useState(null);
  const [queryText, setQueryText] = useState("");
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [result, setResult] = useState(null);
  const [compareList, setCompareList] = useState([]);
  const [historyList, setHistoryList] = useState([]);

  const {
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
  } = useSpeech(language, t.errors.micFailed);

  const loadHealthAndHistory = useCallback(async () => {
    try {
      const [hRes, histRes] = await Promise.all([
        fetch("/api/health"),
        fetch("/api/history"),
      ]);
      if (hRes.ok) setHealth(await hRes.json());
      if (histRes.ok) setHistoryList(await histRes.json());
    } catch {
      // Health badge will simply remain loading/unset if backend unreachable
    }
  }, []);

  useEffect(() => {
    loadHealthAndHistory();
  }, [loadHealthAndHistory]);

  const refreshHistory = useCallback(async () => {
    try {
      const res = await fetch("/api/history");
      if (res.ok) setHistoryList(await res.json());
    } catch {
      // Ignore transient history refresh failure
    }
  }, []);

  const runSearch = useCallback(
    async (text, overrideLang) => {
      const activeLang = overrideLang || language;
      const activeT = TRANSLATIONS[activeLang] || en;
      setLoading(true);
      setErrorMsg("");
      setSpeechError("");

      try {
        const intentRes = await fetch("/api/query", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text, language: activeLang }),
        });

        if (!intentRes.ok) {
          throw new Error("Intent request failed");
        }
        const intent = await intentRes.json();

        if (!intent.found || !intent.crop) {
          setResult(null);
          setCompareList([]);
          setErrorMsg(activeT.errors.notFound);
          return;
        }

        const params = new URLSearchParams({
          crop: intent.crop,
          language: activeLang,
          raw_query: text,
        });
        if (intent.market) params.set("market", intent.market);
        if (intent.state) params.set("state", intent.state);

        const [priceRes, compareRes] = await Promise.all([
          fetch(`/api/prices?${params.toString()}`),
          fetch(`/api/compare?crop=${encodeURIComponent(intent.crop)}`),
        ]);

        if (!priceRes.ok) {
          throw new Error("Price request failed");
        }

        const priceData = await priceRes.json();
        if (!priceData.found) {
          setResult(null);
          setCompareList([]);
          setErrorMsg(activeT.errors.notFound);
          return;
        }

        setResult(priceData);

        if (compareRes.ok) {
          const compareData = await compareRes.json();
          setCompareList(compareData.markets || []);
        } else {
          setCompareList([]);
        }

        await refreshHistory();

        if (priceData.advice?.spoken_text) {
          speak(priceData.advice.spoken_text);
        }
      } catch {
        setErrorMsg(activeT.errors.network);
      } finally {
        setLoading(false);
      }
    },
    [language, refreshHistory, setSpeechError, speak]
  );

  const handleMicClick = () => {
    if (isListening) {
      stopListening();
      return;
    }
    startListening((transcript) => {
      setQueryText(transcript);
      runSearch(transcript);
    });
  };

  return (
    <div className="min-h-screen bg-stone-100 text-stone-900 flex flex-col">
      <HeaderBadges health={health} t={t} />

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 py-5 flex flex-col gap-5">
        <LanguageSelector
          language={language}
          onChange={(nextLang) => {
            stopSpeaking();
            setLanguage(nextLang);
            setErrorMsg("");
            setSpeechError("");
          }}
          label={t.languageLabel}
        />

        <VoiceInput
          queryText={queryText}
          setQueryText={setQueryText}
          onSubmit={(q) => runSearch(q)}
          isListening={isListening}
          onMicClick={handleMicClick}
          speechSupported={speechSupported}
          speechError={speechError}
          loading={loading}
          t={t}
        />

        {errorMsg && (
          <div
            role="alert"
            data-testid="friendly-error"
            className="bg-red-50 border-2 border-red-200 text-red-900 rounded-2xl p-4 flex items-center gap-3 shadow-sm"
          >
            <AlertTriangle className="w-6 h-6 text-red-600 shrink-0" />
            <span className="font-bold text-base">{errorMsg}</span>
          </div>
        )}

        <AnswerCard
          result={result}
          isSpeaking={isSpeaking}
          onSpeakAgain={(spoken) => speak(spoken)}
          onStopSpeaking={stopSpeaking}
          ttsSupported={ttsSupported}
          t={t}
        />

        <CompareMarkets markets={compareList} t={t} />

        <HistoryPanel
          items={historyList}
          onSelect={(pastQuery) => {
            setQueryText(pastQuery);
            runSearch(pastQuery);
          }}
          t={t}
        />
      </main>
    </div>
  );
}
