import { Database, Cpu, Phone, Sprout, AlertCircle } from "lucide-react";

export default function HeaderBadges({ health, t }) {
  const dataLive = health?.data_api === "live";
  const llmLive = health?.llm === "live";
  const twilioReady = health?.twilio === "configured";

  const warnings = [];
  if (health && !dataLive) warnings.push(t.banners.demoData);
  if (health && !llmLive) warnings.push(t.banners.llmRules);
  if (health && !twilioReady) warnings.push(t.banners.phoneUnset);

  return (
    <header className="bg-green-900 text-white shadow-md">
      <div className="max-w-4xl mx-auto px-4 py-4 flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-amber-500 text-green-950 flex items-center justify-center shadow">
              <Sprout className="w-6 h-6" strokeWidth={2.5} />
            </div>
            <div>
              <h1 className="text-2xl font-extrabold tracking-tight leading-tight">
                {t.appName}
              </h1>
              <p className="text-green-100 text-sm">{t.tagline}</p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2 text-xs font-semibold">
            <span
              data-testid="badge-data"
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full ${
                dataLive
                  ? "bg-emerald-500/20 text-emerald-100 border border-emerald-400/40"
                  : "bg-amber-400/20 text-amber-100 border border-amber-300/40"
              }`}
            >
              <Database className="w-3.5 h-3.5" />
              {dataLive ? t.badges.dataLive : t.badges.dataDemo}
            </span>

            <span
              data-testid="badge-llm"
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full ${
                llmLive
                  ? "bg-emerald-500/20 text-emerald-100 border border-emerald-400/40"
                  : "bg-amber-400/20 text-amber-100 border border-amber-300/40"
              }`}
            >
              <Cpu className="w-3.5 h-3.5" />
              {llmLive ? t.badges.llmLive : t.badges.llmRules}
            </span>

            <span
              data-testid="badge-twilio"
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full ${
                twilioReady
                  ? "bg-emerald-500/20 text-emerald-100 border border-emerald-400/40"
                  : "bg-stone-100/15 text-stone-100 border border-stone-200/30"
              }`}
            >
              <Phone className="w-3.5 h-3.5" />
              {twilioReady ? t.badges.twilioConfigured : t.badges.twilioUnset}
            </span>
          </div>
        </div>

        {warnings.length > 0 && (
          <div
            data-testid="key-warnings"
            className="bg-green-950/70 border border-green-700/70 rounded-xl px-3.5 py-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-amber-200"
          >
            <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
            {warnings.map((msg, idx) => (
              <span key={idx} className="font-medium">
                {msg}
                {idx < warnings.length - 1 ? " •" : ""}
              </span>
            ))}
          </div>
        )}
      </div>
    </header>
  );
}
