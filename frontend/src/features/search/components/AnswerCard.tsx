import { useState } from "react";
import { ExpandableText } from "../../../components/ExpandableText";
import { UI, displayName } from "../../../i18n/names";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import type { AnswerGroup } from "../types";
import { keyFacts, tidy } from "../facts";
import { AnswerText } from "./AnswerText";

interface AnswerCardProps {
  group: AnswerGroup;
  isTop?: boolean;
}

export function AnswerCard({ group, isTop = false }: AnswerCardProps) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const { answerText, answerLang, crop, queryText } = group.representative;
  const textLang = ["mr", "hi", "en"].includes(answerLang) ? answerLang : undefined;
  const [original, setOriginal] = useState(false);
  const clean = tidy(answerText) || answerText;
  const shown = original ? answerText : clean;
  const facts = keyFacts(clean, lang);
  const hasFacts = facts.names.length > 0 || facts.amounts.length > 0;
  const districts = group.districts.slice(0, 2).map((d) => displayName(d, lang));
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
      {queryText && (
        <p className="text-sm text-[var(--text)] break-words">
          <span className="font-bold">{UI[lang].askedFor}:</span> {tidy(queryText)}
        </p>
      )}
      {hasFacts && (
        <div className="rounded-lg bg-[var(--card)] border border-[var(--border)] p-3 text-sm text-[var(--text)] space-y-1">
          <p className="font-bold">{UI[lang].facts}</p>
          {facts.names.length > 0 && (
            <p>
              {UI[lang].chemicals}: <strong lang="en">{facts.names.join(", ")}</strong>
            </p>
          )}
          {facts.amounts.length > 0 && (
            <p>
              {UI[lang].amounts}: <strong>{facts.amounts.join(", ")}</strong>
            </p>
          )}
          {facts.names.some((n) => n.startsWith("NPK")) && <p className="text-xs">{UI[lang].npk}</p>}
          <p className="text-xs text-[var(--text-muted)]">{UI[lang].check}</p>
        </div>
      )}
      {answerLang === "mr" && lang !== "mr" && <p className="text-xs font-bold text-[var(--text-muted)]">{UI[lang].inMarathi}</p>}
      <ExpandableText
        key={String(original)}
        text={shown}
        textLang={textLang}
        className={`leading-relaxed text-[var(--text)] ${isTop ? "text-lg" : "text-base"}`}
      >
        {original ? <span className="whitespace-pre-wrap">{answerText}</span> : <AnswerText text={clean} />}
      </ExpandableText>
      {clean !== answerText.trim() && (
        <button type="button" onClick={() => setOriginal((v) => !v)} className="text-xs underline text-[var(--text-muted)] cursor-pointer">
          {original ? UI[lang].tidy : UI[lang].original}
        </button>
      )}
      <p className="text-xs text-[var(--text-muted)] break-words">{meta.join(" · ")}</p>
    </article>
  );
}
