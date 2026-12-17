import { ExpandableText } from "../components/ExpandableText";
import { getEvaluation } from "../features/evaluation/api";
import { CoverageChart } from "../features/evaluation/components/CoverageChart";
import { DataTable } from "../features/evaluation/components/DataTable";
import { count, percent } from "../features/evaluation/format";
import type { EvaluationData } from "../features/evaluation/types";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";
import { useResource } from "../lib/useResource";

type LangRow = EvaluationData["sets"][number]["byLang"][number];
const SCORES = ["baselineTop1", "productTop1", "baselineTop3", "productTop3"] as const;

/** "15/18 (83%)": the count matters more than the share on a set this small. Phones show the count. */
const score = (share: number | null, n: number | null, none: string) =>
  share === null || n === null ? (
    none
  ) : (
    <span className="whitespace-nowrap">
      {Math.round(share * n)}/{n}
      <span className="hidden sm:inline"> ({percent(share, none)})</span>
    </span>
  );
const total = (rows: LangRow[]) => rows.reduce((sum, r) => sum + (r.n ?? 0), 0) || null;
function overall(rows: LangRow[], key: (typeof SCORES)[number]) {
  const n = total(rows);
  if (n === null || rows.some((r) => r.n !== null && r[key] === null)) return null;
  return rows.reduce((sum, r) => sum + (r[key] ?? 0) * (r.n ?? 0), 0) / n;
}

const H2 = "text-lg font-bold text-[var(--text)]";
const MUTED = "text-sm text-[var(--text-muted)]";

export function Evaluation() {
  const { lang } = useLang();
  const s = getStrings(lang);
  const e = s.evaluation;
  const { data, failed, retry } = useResource<EvaluationData>(getEvaluation);
  const none = e.notMeasured;

  return (
    <div lang={lang} className="w-full min-h-[calc(100vh-4rem)] px-4 sm:px-6 md:px-10 py-6 space-y-6">
      <h1 className="text-3xl md:text-4xl font-bold text-[var(--text)]">{e.heading}</h1>

      {failed ? (
        <div role="alert" className="card-surface p-5 space-y-3">
          <p className="font-bold text-red-600">{e.loadFailed}</p>
          <button
            type="button"
            onClick={retry}
            className="px-5 py-2 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] text-sm font-bold cursor-pointer"
          >
            {s.common.retry}
          </button>
        </div>
      ) : !data ? (
        <p role="status" className={MUTED}>
          {s.common.loading}
        </p>
      ) : (
        <>
          <ul className="card-surface p-4 max-w-3xl space-y-1.5 list-disc pl-8 text-sm text-[var(--text)]">
            {e.how.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>

          {data.generatedAt && (
            <p className={MUTED}>
              {e.generatedAt}: {data.generatedAt}
            </p>
          )}

          <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
            <section className="md:col-span-7 space-y-3 min-w-0">
              <h2 className={H2}>{e.sec1}</h2>
              {data.sets.length === 0 && <p className={MUTED}>{none}</p>}
              {data.sets.map((set) => (
                <div key={set.id} className="space-y-1.5">
                  <p className={MUTED}>
                    <span lang="en">{set.name}</span>. {e.setSize}: {count(set.size, none)}
                  </p>
                  <DataTable
                    head={[e.colLanguage, e.baselineTop1, e.productTop1, e.baselineTop3, e.productTop3]}
                    rows={[
                      ...set.byLang.map((row) => [
                        s.languages[row.lang],
                        ...SCORES.map((key) => score(row[key], row.n, none)),
                      ]),
                      [
                        <strong>{e.allRow}</strong>,
                        ...SCORES.map((key) => <strong>{score(overall(set.byLang, key), total(set.byLang), none)}</strong>),
                      ],
                    ]}
                  />
                </div>
              ))}
            </section>

            <section className="md:col-span-5 space-y-3 min-w-0">
              <h2 className={H2}>{e.sec2}</h2>
              <CoverageChart curve={data.curve} />
            </section>
          </div>

          <section className="space-y-3">
            <h2 className={H2}>{e.sec3}</h2>
            {data.ablations.length === 0 ? (
              <p className={MUTED}>{none}</p>
            ) : (
              <>
                <p className={MUTED}>{e.abNote}</p>
                <DataTable
                  head={[e.colMethod, e.colMetric, "A", "B"]}
                  rows={data.ablations.map((row) => [
                    <span lang="en">{row.name}</span>,
                    <span lang="en">{row.metric}</span>,
                    percent(row.a, none),
                    percent(row.b, none),
                  ])}
                />
              </>
            )}
          </section>

          <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
            <section className="md:col-span-7 space-y-3 min-w-0">
              <h2 className={H2}>{e.sec4}</h2>
              {data.failures.length === 0 ? (
                <p className={MUTED}>{data.generatedAt ? e.noFailures : none}</p>
              ) : (
                <ul className="space-y-3">
                  {data.failures.map((f, i) => (
                    <li key={i} className="card-surface p-4 space-y-1.5 text-sm">
                      <p lang={f.lang} className="font-bold text-[var(--text)] break-words">
                        {f.query}
                      </p>
                      <p lang="en" className={MUTED}>
                        {f.reason}
                      </p>
                      {f.shown && (
                        <>
                          <p className="font-semibold text-[var(--text)]">{e.shown}</p>
                          <ExpandableText text={f.shown} className={MUTED} />
                        </>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="md:col-span-5 space-y-3 min-w-0">
              <h2 className={H2}>{e.sec5}</h2>
              <DataTable
                rows={(Object.keys(e.scale) as (keyof typeof e.scale)[]).map((k) => [
                  e.scale[k],
                  count(data.scale[k], none),
                ])}
              />
            </section>
          </div>
        </>
      )}
    </div>
  );
}
