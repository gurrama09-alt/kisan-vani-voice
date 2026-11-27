import { Mic, MicOff, Search, Sparkles } from "lucide-react";

export default function VoiceInput({
  queryText,
  setQueryText,
  onSubmit,
  isListening,
  onMicClick,
  speechSupported,
  speechError,
  loading,
  t,
}) {
  const handleFormSubmit = (e) => {
    e.preventDefault();
    if (queryText.trim()) {
      onSubmit(queryText.trim());
    }
  };

  return (
    <section className="bg-white rounded-3xl border border-stone-200 shadow-sm p-5 sm:p-6 flex flex-col items-center gap-5">
      {/* Big Central Mic Button */}
      <div className="flex flex-col items-center gap-3">
        <button
          type="button"
          data-testid="mic-button"
          onClick={onMicClick}
          disabled={loading}
          aria-label={isListening ? t.voice.stopListening : t.voice.tapToSpeak}
          className={`relative w-24 h-24 rounded-full flex items-center justify-center text-white shadow-lg transition-transform active:scale-95 ${
            isListening
              ? "bg-red-600 ring-8 ring-red-200 animate-pulse"
              : "bg-green-800 hover:bg-green-900 ring-8 ring-green-100"
          }`}
        >
          {isListening ? (
            <MicOff className="w-10 h-10" strokeWidth={2.5} />
          ) : (
            <Mic className="w-10 h-10" strokeWidth={2.5} />
          )}
        </button>

        <p className="text-base font-bold text-stone-800 text-center">
          {isListening ? t.voice.listening : t.voice.tapToSpeak}
        </p>

        {!speechSupported && (
          <p className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-1.5 text-center">
            {t.voice.unsupported}
          </p>
        )}

        {speechError && (
          <p
            role="alert"
            className="text-sm font-semibold text-red-700 bg-red-50 border border-red-200 rounded-xl px-4 py-2 text-center"
          >
            {speechError}
          </p>
        )}
      </div>

      {/* Text Fallback Form */}
      <form onSubmit={handleFormSubmit} className="w-full flex flex-col sm:flex-row gap-2.5">
        <input
          type="text"
          data-testid="query-input"
          value={queryText}
          onChange={(e) => setQueryText(e.target.value)}
          placeholder={t.voice.placeholder}
          className="flex-1 min-h-[50px] px-4 py-3 rounded-2xl border-2 border-stone-300 text-stone-900 text-base font-medium focus:outline-none focus:border-green-800"
        />
        <button
          type="submit"
          data-testid="submit-query"
          disabled={loading || !queryText.trim()}
          className="min-h-[50px] px-6 py-3 rounded-2xl bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-green-950 font-extrabold text-base flex items-center justify-center gap-2 shadow-sm transition-colors"
        >
          <Search className="w-5 h-5" />
          <span>{loading ? t.voice.searching : t.voice.searchBtn}</span>
        </button>
      </form>

      {/* Quick-Tap Sample Chips */}
      <div className="w-full flex flex-wrap items-center gap-2 pt-1">
        <span className="text-xs font-bold uppercase tracking-wide text-stone-500 flex items-center gap-1 mr-1">
          <Sparkles className="w-3.5 h-3.5 text-amber-600" />
          {t.voice.tryAsking}
        </span>
        {t.voice.samples.map((sample) => (
          <button
            key={sample}
            type="button"
            onClick={() => {
              setQueryText(sample);
              onSubmit(sample);
            }}
            className="min-h-[40px] px-3.5 py-1.5 rounded-xl bg-stone-100 hover:bg-green-50 hover:text-green-900 border border-stone-200 text-stone-800 text-sm font-semibold transition-colors"
          >
            {sample}
          </button>
        ))}
      </div>
    </section>
  );
}
