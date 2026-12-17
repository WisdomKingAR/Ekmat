import type { AnswerGroup } from "../api/types";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";

interface AnswerCardProps {
  group: AnswerGroup;
  isTop?: boolean;
}

export function AnswerCard({ group, isTop = false }: AnswerCardProps) {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <article
      className={`rounded-xl border border-[var(--border)] p-5 flex flex-col sm:flex-row sm:items-stretch gap-4 ${
        isTop ? "bg-[#EEF4EC] dark:bg-[#1A2418]" : "bg-[var(--card)]"
      }`}
    >
      <div className="sm:pr-4 sm:border-r sm:border-[var(--border)] flex items-start justify-start shrink-0">
        <span
          lang="mr"
          className="inline-flex items-center px-3 py-1.5 rounded-md bg-[var(--success)] text-white text-xs font-bold whitespace-nowrap"
        >
          {s.search.agreement(group.agreement)}
        </span>
      </div>

      <div className="flex-1 space-y-2 min-w-0">
        <div className="flex items-center justify-between gap-2 pb-2 border-b border-[var(--border)]">
          <span lang={lang} className="text-base font-bold text-[var(--text)]">
            {s.search.count(group.count)}
          </span>
          <span className="text-[11px] px-2 py-0.5 rounded bg-[var(--border)] text-[var(--text-muted)] font-semibold">
            {s.search.sampleBadge}
          </span>
        </div>
        <p lang="mr" className="text-base leading-relaxed text-[var(--text)]">
          {group.answer}
        </p>
      </div>

      <div className="sm:pl-4 flex sm:flex-col items-center sm:items-end justify-between sm:justify-start gap-2 shrink-0">
        <span lang={lang} className="text-xs font-medium text-[var(--text-muted)] whitespace-nowrap">
          {s.search.year(group.year)}
        </span>
        <span
          lang="mr"
          className="inline-flex items-center px-2.5 py-0.5 rounded-md bg-[var(--accent)]/40 text-[var(--text)] text-xs font-bold"
        >
          {group.district}
        </span>
      </div>
    </article>
  );
}
