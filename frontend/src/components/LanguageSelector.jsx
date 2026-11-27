import { Globe } from "lucide-react";

const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "hi", label: "हिन्दी" },
  { code: "te", label: "తెలుగు" },
];

export default function LanguageSelector({ language, onChange, label }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2 bg-white rounded-2xl border border-stone-200 p-3 shadow-sm">
      <div className="flex items-center gap-2 text-stone-700 font-semibold text-sm pl-1">
        <Globe className="w-4 h-4 text-green-800" />
        <span>{label}</span>
      </div>
      <div className="flex flex-wrap gap-2" role="group" aria-label={label}>
        {LANGUAGES.map((lang) => {
          const active = language === lang.code;
          return (
            <button
              key={lang.code}
              type="button"
              data-testid={`lang-${lang.code}`}
              onClick={() => onChange(lang.code)}
              className={`min-h-[44px] px-4 py-2 rounded-xl font-bold text-sm transition-colors ${
                active
                  ? "bg-green-900 text-white shadow-sm"
                  : "bg-stone-100 text-stone-800 hover:bg-stone-200"
              }`}
            >
              {lang.label}
            </button>
          );
        })}
      </div>
    </div>
  );
}
