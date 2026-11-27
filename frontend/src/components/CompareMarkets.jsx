import { Trophy } from "lucide-react";

export default function CompareMarkets({ markets = [], t }) {
  if (!markets.length) return null;

  return (
    <section
      data-testid="compare-markets"
      className="bg-white rounded-3xl border border-stone-200 shadow-sm p-5 sm:p-6"
    >
      <h3 className="text-lg font-extrabold text-stone-900 mb-3">
        {t.compare.title}
      </h3>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-stone-200 text-xs uppercase text-stone-500">
              <th className="py-2.5 pr-3">{t.compare.market}</th>
              <th className="py-2.5 px-3">{t.compare.state}</th>
              <th className="py-2.5 px-3">{t.compare.range}</th>
              <th className="py-2.5 pl-3 text-right">{t.compare.modal}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100 text-sm">
            {markets.map((m) => (
              <tr
                key={`${m.market}-${m.state}`}
                className={
                  m.is_best ? "bg-emerald-50 font-bold text-emerald-950" : "text-stone-800"
                }
              >
                <td className="py-3 pr-3">
                  <div className="flex items-center gap-2">
                    <span>{m.market}</span>
                    {m.is_best && (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-700 text-white text-[11px] font-bold">
                        <Trophy className="w-3 h-3" />
                        {t.compare.best}
                      </span>
                    )}
                  </div>
                </td>
                <td className="py-3 px-3 text-stone-600">{m.state}</td>
                <td className="py-3 px-3">
                  ₹{Math.round(m.min_price)} - ₹{Math.round(m.max_price)}
                </td>
                <td className="py-3 pl-3 text-right font-extrabold">
                  ₹{Math.round(m.modal_price).toLocaleString("en-IN")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
