import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import evaluationData from "../data/evaluation.json";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";

function formatMetric(val: number | string | null | undefined, notMeasured: string) {
  if (val === null || val === undefined) return notMeasured;
  return typeof val === "number" ? `${val}%` : val;
}

export function Evaluation() {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <div className="w-full min-h-[calc(100vh-4rem)] px-6 md:px-10 py-6 space-y-6">
      <h1 lang={lang} className="text-3xl md:text-4xl font-bold text-[var(--text)]">
        {s.evaluation.heading}
      </h1>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
        <section className="md:col-span-6 space-y-3">
          <h2 className="text-lg font-bold text-[var(--text)]">
            {s.evaluation.sec1}
          </h2>
          <div className="card-surface overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-[var(--border)] bg-[var(--border)]/35">
                  <th lang={lang} className="p-3 font-bold">{s.evaluation.colLanguage}</th>
                  <th className="p-3 font-bold">{s.evaluation.colAccuracy}</th>
                  <th className="p-3 font-bold">{s.evaluation.colAnswered}</th>
                </tr>
              </thead>
              <tbody>
                {evaluationData.languages.map((row) => (
                  <tr key={row.language} className="border-b border-[var(--border)] last:border-b-0">
                    <td className="p-3 font-semibold">{row.language}</td>
                    <td lang={lang} className="p-3 text-[var(--text-muted)]">
                      {formatMetric(row.accuracy, s.evaluation.notMeasured)}
                    </td>
                    <td lang={lang} className="p-3 text-[var(--text-muted)]">
                      {formatMetric(row.answered, s.evaluation.notMeasured)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <h2 className="text-lg font-bold text-[var(--text)] pt-2">
            {s.evaluation.sec2}
          </h2>
        </section>

        <section className="md:col-span-6">
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={evaluationData.languages}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="language" stroke="var(--text)" />
                <YAxis domain={[0, 100]} ticks={[0, 25, 50, 75, 100]} unit="%" stroke="var(--text)" />
                <Tooltip />
                <Legend verticalAlign="top" align="right" />
                <Bar dataKey="accuracy" name="Accuracy" fill="var(--success)" radius={[4, 4, 0, 0]} />
                <Bar dataKey="answered" name="Answered" fill="var(--accent)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
        <section className="md:col-span-5 space-y-3">
          <h2 className="text-lg font-bold text-[var(--text)]">
            {s.evaluation.sec3}
          </h2>
          <div className="card-surface overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-[var(--border)] bg-[var(--border)]/35">
                  <th className="p-3 font-bold">{s.evaluation.colMethod}</th>
                  <th className="p-3 font-bold">{s.evaluation.colAccuracy}</th>
                </tr>
              </thead>
              <tbody>
                {evaluationData.ablations.map((row) => (
                  <tr key={row.method} className="border-b border-[var(--border)] last:border-b-0">
                    <td className="p-3 font-semibold">{row.method}</td>
                    <td lang={lang} className="p-3 text-[var(--text-muted)]">
                      {formatMetric(row.accuracy, s.evaluation.notMeasured)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="md:col-span-4 space-y-3">
          <h2 className="text-lg font-bold text-[var(--text)]">
            {s.evaluation.sec4}
          </h2>
          <ul className="list-disc pl-5 space-y-1.5 text-sm text-[var(--text-muted)]">
            {s.evaluation.failures.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </section>

        <section className="md:col-span-3 space-y-3">
          <h2 className="text-lg font-bold text-[var(--text)]">
            {s.evaluation.sec5}
          </h2>
          <ul className="list-disc pl-5 space-y-1.5 text-sm text-[var(--text-muted)]">
            <li>
              {s.evaluation.feasibility.deployment}:{" "}
              <span lang={lang}>{formatMetric(evaluationData.feasibility.deployment, s.evaluation.notMeasured)}</span>
            </li>
            <li>
              {s.evaluation.feasibility.scalability}:{" "}
              <span lang={lang}>{formatMetric(evaluationData.feasibility.scalability, s.evaluation.notMeasured)}</span>
            </li>
          </ul>
        </section>
      </div>
    </div>
  );
}
