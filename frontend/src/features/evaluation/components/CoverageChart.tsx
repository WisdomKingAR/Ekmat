import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import { percent } from "../format";
import type { EvaluationData } from "../types";

/** Accuracy when answered (y) against share of questions answered (x). */
export function CoverageChart({ curve }: { curve: EvaluationData["curve"] }) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const points = curve
    .filter((p) => p.coverage !== null && p.accuracyWhenAnswered !== null)
    .sort((a, b) => a.coverage! - b.coverage!);

  if (points.length === 0) {
    return <p className="card-surface p-5 text-sm text-[var(--text-muted)]">{s.evaluation.notMeasured}</p>;
  }

  const tick = (v: number) => `${Math.round(v * 100)}%`;

  return (
    <div className="card-surface p-3 space-y-2">
      <p className="text-xs font-semibold text-[var(--text-muted)]">{s.evaluation.yAxis}</p>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 8, right: 16, bottom: 4, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey="coverage" type="number" domain={[0, 1]} tickFormatter={tick} stroke="var(--text)" />
            <YAxis domain={[0, 1]} tickFormatter={tick} stroke="var(--text)" />
            <Tooltip
              formatter={(v: number) => [percent(v, s.evaluation.notMeasured), s.evaluation.yAxis]}
              labelFormatter={(v: number) => `${s.evaluation.xAxis}: ${percent(v, s.evaluation.notMeasured)}`}
              contentStyle={{ background: "var(--card)", border: "1px solid var(--border)" }}
            />
            <Line dataKey="accuracyWhenAnswered" stroke="var(--success)" strokeWidth={2.5} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <p className="text-xs font-semibold text-[var(--text-muted)] text-center">{s.evaluation.xAxis}</p>
    </div>
  );
}
