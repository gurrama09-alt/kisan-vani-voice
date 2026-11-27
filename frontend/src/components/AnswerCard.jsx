import {
  Volume2,
  Square,
  TrendingUp,
  Clock,
  Minus,
  MapPin,
  Calendar,
  Info,
} from "lucide-react";
import TrendChart from "./TrendChart";

export default function AnswerCard({
  result,
  isSpeaking,
  onSpeakAgain,
  onStopSpeaking,
  ttsSupported,
  t,
}) {
  if (!result || !result.found || !result.record || !result.advice) return null;

  const { record, advice, source } = result;

  const adviceStyle =
    advice.action === "Sell today"
      ? {
          bg: "bg-emerald-50 border-emerald-300 text-emerald-950",
          pill: "bg-emerald-700 text-white",
          Icon: TrendingUp,
        }
      : advice.action === "Wait 2-3 days"
      ? {
          bg: "bg-amber-50 border-amber-300 text-amber-950",
          pill: "bg-amber-600 text-white",
          Icon: Clock,
        }
      : {
          bg: "bg-sky-50 border-sky-300 text-sky-950",
          pill: "bg-sky-700 text-white",
          Icon: Minus,
        };

  const AdviceIcon = adviceStyle.Icon;

  return (
    <section
      data-testid="answer-card"
      className="bg-white rounded-3xl border-2 border-green-800/20 shadow-md p-5 sm:p-6 flex flex-col gap-5"
    >
      {/* Top Location & Source Row */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-green-950">
            {record.crop}
          </h2>
          <div className="flex flex-wrap items-center gap-3 text-sm font-semibold text-stone-600 mt-1">
            <span className="inline-flex items-center gap-1">
              <MapPin className="w-4 h-4 text-green-800" />
              {record.market}, {record.state}
            </span>
            <span className="inline-flex items-center gap-1">
              <Calendar className="w-4 h-4 text-green-800" />
              {record.date}
            </span>
          </div>
        </div>

        <span
          className={`px-3 py-1 rounded-full text-xs font-bold ${
            source === "live"
              ? "bg-emerald-100 text-emerald-900"
              : "bg-amber-100 text-amber-900"
          }`}
        >
          {source === "live" ? t.answer.liveTag : t.answer.demoTag}
        </span>
      </div>

      {/* Price Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div className="sm:col-span-1 bg-green-900 text-white rounded-2xl p-4 flex flex-col justify-center">
          <span className="text-xs uppercase tracking-wide text-green-200 font-bold">
            {t.answer.modalPrice}
          </span>
          <div className="text-3xl font-black mt-1">
            ₹{Math.round(record.modal_price).toLocaleString("en-IN")}
          </div>
          <span className="text-xs text-green-100">{t.answer.perQuintal}</span>
        </div>

        <div className="bg-stone-100 rounded-2xl p-4 flex flex-col justify-center border border-stone-200">
          <span className="text-xs uppercase tracking-wide text-stone-500 font-bold">
            {t.answer.minPrice}
          </span>
          <div className="text-2xl font-extrabold text-stone-900 mt-1">
            ₹{Math.round(record.min_price).toLocaleString("en-IN")}
          </div>
          <span className="text-xs text-stone-500">{t.answer.perQuintal}</span>
        </div>

        <div className="bg-stone-100 rounded-2xl p-4 flex flex-col justify-center border border-stone-200">
          <span className="text-xs uppercase tracking-wide text-stone-500 font-bold">
            {t.answer.maxPrice}
          </span>
          <div className="text-2xl font-extrabold text-stone-900 mt-1">
            ₹{Math.round(record.max_price).toLocaleString("en-IN")}
          </div>
          <span className="text-xs text-stone-500">{t.answer.perQuintal}</span>
        </div>
      </div>

      {/* 7-Day Trend SVG Chart */}
      <TrendChart history={record.history_7d} title={t.answer.trendTitle} />

      {/* Advice Box */}
      <div className={`rounded-2xl border p-4 flex flex-col gap-2 ${adviceStyle.bg}`}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-bold uppercase tracking-wide opacity-80">
            {t.answer.adviceTitle}
          </span>
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-bold ${adviceStyle.pill}`}
          >
            <AdviceIcon className="w-4 h-4" />
            {advice.action_localized}
          </span>
        </div>
        <p className="text-base font-semibold">{advice.reason}</p>
        <p className="text-xs flex items-center gap-1.5 opacity-80 pt-1">
          <Info className="w-3.5 h-3.5 shrink-0" />
          {advice.disclaimer}
        </p>
      </div>

      {/* Voice Playback Controls */}
      <div className="flex flex-wrap items-center gap-3">
        <button
          type="button"
          data-testid="speak-again-btn"
          disabled={!ttsSupported}
          onClick={() => onSpeakAgain(advice.spoken_text)}
          className="min-h-[48px] flex-1 sm:flex-none px-5 py-3 rounded-2xl bg-green-800 hover:bg-green-900 disabled:opacity-50 text-white font-bold text-base inline-flex items-center justify-center gap-2 shadow-sm"
        >
          <Volume2 className="w-5 h-5" />
          <span>{t.answer.speakAgain}</span>
        </button>

        <button
          type="button"
          data-testid="stop-speaking-btn"
          disabled={!ttsSupported}
          onClick={onStopSpeaking}
          className={`min-h-[48px] px-5 py-3 rounded-2xl font-bold text-base inline-flex items-center justify-center gap-2 border-2 transition-colors ${
            isSpeaking
              ? "bg-red-600 border-red-600 text-white"
              : "bg-white border-stone-300 text-stone-800 hover:bg-stone-100"
          }`}
        >
          <Square className="w-4 h-4 fill-current" />
          <span>{t.answer.stopSpeaking}</span>
        </button>
      </div>
    </section>
  );
}
