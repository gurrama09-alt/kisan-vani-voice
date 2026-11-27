import { History, ArrowUpRight } from "lucide-react";

export default function HistoryPanel({ items = [], onSelect, t }) {
  return (
    <section
      data-testid="history-panel"
      className="bg-white rounded-3xl border border-stone-200 shadow-sm p-5 sm:p-6"
    >
      <div className="flex items-center justify-between gap-2 mb-3">
        <div>
          <h3 className="text-lg font-extrabold text-stone-900 flex items-center gap-2">
            <History className="w-5 h-5 text-green-800" />
            {t.history.title}
          </h3>
          <p className="text-xs text-stone-500">{t.history.subtitle}</p>
        </div>
      </div>

      {items.length === 0 ? (
        <p className="text-sm text-stone-500 py-3">{t.history.empty}</p>
      ) : (
        <ul className="divide-y divide-stone-100">
          {items.map((item) => (
            <li key={item.id}>
              <button
                type="button"
                onClick={() => onSelect(item.raw_query || `${item.crop} in ${item.market}`)}
                className="w-full min-h-[48px] py-3 px-2 hover:bg-stone-50 rounded-xl flex items-center justify-between gap-3 text-left transition-colors"
              >
                <div className="min-w-0">
                  <div className="font-bold text-stone-900 truncate">
                    {item.crop} — {item.market}
                  </div>
                  <div className="text-xs text-stone-500 truncate">
                    {item.raw_query}
                  </div>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  <span className="font-extrabold text-green-900">
                    ₹{Math.round(item.modal_price).toLocaleString("en-IN")}
                  </span>
                  <ArrowUpRight className="w-4 h-4 text-stone-400" />
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
