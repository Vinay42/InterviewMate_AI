export default function TrendBars({ points = [] }) {
  const max = Math.max(...points.map((p) => p.averageScore), 100);

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
      <h3 className="text-white font-semibold mb-4">Performance Trends</h3>
      <div className="space-y-3">
        {points.length === 0 ? (
          <p className="text-sm text-slate-400">No trend data yet.</p>
        ) : (
          points.map((item) => (
            <div key={item.period}>
              <div className="flex justify-between text-xs text-slate-300 mb-1">
                <span>{item.period}</span>
                <span>{item.averageScore}</span>
              </div>
              <div className="h-2 rounded bg-slate-800 overflow-hidden">
                <div className="h-full bg-cyan-400" style={{ width: `${(item.averageScore / max) * 100}%` }} />
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
