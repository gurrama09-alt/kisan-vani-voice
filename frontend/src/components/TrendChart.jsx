export default function TrendChart({ history = [], title }) {
  if (!history.length) return null;

  const prices = history.map((h) => h.modal_price);
  const minVal = Math.min(...prices);
  const maxVal = Math.max(...prices);
  const range = maxVal - minVal || 1;

  const width = 360;
  const height = 110;
  const padX = 16;
  const padY = 16;
  const usableW = width - padX * 2;
  const usableH = height - padY * 2;

  const points = history.map((pt, idx) => {
    const x =
      history.length === 1
        ? width / 2
        : padX + (idx / (history.length - 1)) * usableW;
    const y = padY + usableH - ((pt.modal_price - minVal) / range) * usableH;
    return { ...pt, x, y };
  });

  const polylinePts = points.map((p) => `${p.x},${p.y}`).join(" ");
  const areaPts = `${points[0].x},${height - padY} ${polylinePts} ${
    points[points.length - 1].x
  },${height - padY}`;

  return (
    <div className="bg-stone-50 rounded-2xl border border-stone-200 p-4">
      <div className="flex items-center justify-between text-xs font-bold text-stone-600 mb-2">
        <span>{title}</span>
        <span>
          ₹{Math.round(minVal)} – ₹{Math.round(maxVal)}
        </span>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full h-28 overflow-visible"
        role="img"
        aria-label={title}
      >
        <defs>
          <linearGradient id="kvTrendFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#15803d" stopOpacity="0.28" />
            <stop offset="100%" stopColor="#15803d" stopOpacity="0.02" />
          </linearGradient>
        </defs>
        <polygon points={areaPts} fill="url(#kvTrendFill)" />
        <polyline
          fill="none"
          stroke="#15803d"
          strokeWidth="3"
          strokeLinecap="round"
          strokeLinejoin="round"
          points={polylinePts}
        />
        {points.map((pt, idx) => (
          <g key={pt.date + idx}>
            <circle
              cx={pt.x}
              cy={pt.y}
              r={idx === points.length - 1 ? 5 : 3.5}
              fill={idx === points.length - 1 ? "#d97706" : "#15803d"}
              stroke="#ffffff"
              strokeWidth="1.5"
            />
          </g>
        ))}
      </svg>

      <div className="flex justify-between text-[11px] font-medium text-stone-500 mt-1">
        <span>{history[0]?.date}</span>
        <span>{history[history.length - 1]?.date}</span>
      </div>
    </div>
  );
}
