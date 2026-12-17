import { ExpandableText } from "../../../components/ExpandableText";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import type { AnswerGroup } from "../types";

interface AnswerCardProps {
  group: AnswerGroup;
  isTop?: boolean;
}

export function AnswerCard({ group, isTop = false }: AnswerCardProps) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const { answerText, answerLang, crop } = group.representative;
  const textLang = ["mr", "hi", "en"].includes(answerLang) ? answerLang : undefined;

  return (
    <article
      lang={lang}
      className={`rounded-xl border border-[var(--border)] p-5 flex flex-col sm:flex-row sm:items-stretch gap-4 ${
        isTop ? "bg-[#EEF4EC] dark:bg-[#1A2418]" : "bg-[var(--card)]"
      }`}
    >
      <div className="sm:pr-4 sm:border-r sm:border-[var(--border)] flex flex-wrap sm:flex-col items-start justify-start gap-2 shrink-0 sm:max-w-40">
        <span className="inline-flex items-center px-3 py-1.5 rounded-md bg-[var(--success)] text-white text-xs font-bold">
          {s.search.count(group.size)}
        </span>
        {group.stale && (
          <span className="inline-flex items-center px-3 py-1.5 rounded-md bg-red-700 text-white text-xs font-bold">
            {s.search.old}
          </span>
        )}
      </div>

      <div className="flex-1 min-w-0">
        <ExpandableText
          text={answerText}
          textLang={textLang}
          className="text-base leading-relaxed text-[var(--text)]"
        />
      </div>

      <div className="sm:pl-4 flex flex-wrap sm:flex-col items-start sm:items-end gap-2 shrink-0 sm:max-w-44 min-w-0">
        <span className="text-xs font-medium text-[var(--text-muted)] whitespace-nowrap">
          {s.search.years(group.yearFirst, group.yearLast)}
        </span>
        {group.districts.map((district) => (
          <span
            key={district}
            lang="en"
            className="inline-flex items-center px-2.5 py-0.5 rounded-md bg-[var(--accent)]/40 text-[var(--text)] text-xs font-bold"
          >
            {district}
          </span>
        ))}
        {crop && (
          <span
            lang="en"
            className="max-w-full break-words sm:text-right px-2.5 py-0.5 rounded-md border border-[var(--border)] text-[var(--text)] text-xs font-medium"
          >
            {crop}
          </span>
        )}
      </div>
    </article>
  );
}
