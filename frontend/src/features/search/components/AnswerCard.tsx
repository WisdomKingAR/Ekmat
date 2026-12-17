import { ExpandableText } from "../../../components/ExpandableText";
import { UI, displayName } from "../../../i18n/names";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import type { AnswerGroup } from "../types";
import { AnswerText } from "./AnswerText";

interface AnswerCardProps {
  group: AnswerGroup;
  isTop?: boolean;
}

export function AnswerCard({ group, isTop = false }: AnswerCardProps) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const { answerText, answerLang, crop } = group.representative;
  const textLang = ["mr", "hi", "en"].includes(answerLang) ? answerLang : undefined;
  const districts = group.districts.slice(0, 3).map((d) => displayName(d, lang));
  if (group.districts.length > 3) districts.push("…");
  const meta = [
    crop && displayName(crop, lang),
    s.search.years(group.yearFirst, group.yearLast),
    districts.join(", "),
  ].filter(Boolean);

  return (
    <article
      lang={lang}
      className={`rounded-xl border p-4 sm:p-5 space-y-3 ${
        isTop ? "border-[var(--success)] border-2 bg-[#EEF4EC] dark:bg-[#1A2418]" : "border-[var(--border)] bg-[var(--card)]"
      }`}
    >
      {(isTop || group.size > 1 || group.stale) && (
        <div className="flex flex-wrap items-center gap-2 text-xs font-bold">
          {isTop && <span className="text-[var(--text)] text-sm">{UI[lang].best}</span>}
          {group.size > 1 && (
            <span className="px-2.5 py-1 rounded-md bg-[var(--success)] text-white">{s.search.count(group.size)}</span>
          )}
          {group.stale && <span className="px-2.5 py-1 rounded-md bg-red-700 text-white">{s.search.old}</span>}
        </div>
      )}
      <ExpandableText
        text={answerText}
        textLang={textLang}
        className={`leading-relaxed text-[var(--text)] ${isTop ? "text-lg" : "text-base"}`}
      >
        <AnswerText text={answerText} />
      </ExpandableText>
      <p className="text-xs text-[var(--text-muted)] break-words">{meta.join(" · ")}</p>
    </article>
  );
}
