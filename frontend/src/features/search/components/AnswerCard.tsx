import { useState } from "react";
import { ExpandableText } from "../../../components/ExpandableText";
import { UI, displayName } from "../../../i18n/names";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import type { AnswerGroup } from "../types";
import { keyFacts, methods, tidy } from "../facts";
import { forbidsDose, hazards } from "../safety";
import { problemIn } from "../problem";
import { AnswerText } from "./AnswerText";
import { HazardNote } from "./HazardNote";
import { SafetyNote } from "./SafetyNote";
import { ShareButton } from "./ShareButton";

const PESTICIDE = /कीटकनाशक|बुरशीनाशक|तणनाशक|कीटनाशक|फफूंदनाशक|खरपतवारनाशक|insecticide|fungicide|herbicide|pesticide/i;
const FERTILISER = /^(?:NPK|Urea|DAP|Humic|Trichoderma|Neem)/;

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
  const how = methods(clean, lang);
  const found = hazards(answerText, crop);
  // A dose of something banned, or banned here, is never pulled out in large type or shared.
  const noDose = forbidsDose(found, answerText);
  const sprayed = found.length > 0 || PESTICIDE.test(answerText) || facts.names.some((n) => !FERTILISER.test(n.name));
  const districts = group.districts.slice(0, 2).map((d) => displayName(d, lang));
  const meta = [
    crop && displayName(crop, lang).replace(/\s*\(.*\)/, ""),
    s.search.years(group.yearFirst, group.yearLast),
    ...districts,
  ].filter(Boolean);
  // "चना: उकठा": lets the farmer see at once whether this is their crop and problem
  const cropName = crop ? displayName(crop, lang).replace(/\s*\(.*\)/, "") : "";
  const topic = [cropName, problemIn(queryText ?? "", lang)].filter(Boolean).join(": ");
  const chemicals = facts.names.map(({ name, word }) => (word && lang !== "en" ? `${word} (${name})` : name));
  // Hindi and English readers get the summary first, with the Marathi text folded. Never fold a warning.
  const short = answerLang === "mr" && lang !== "mr" && found.length === 0 && (chemicals.length > 0 || facts.amounts.length > 0);
  const rows = [
    { label: UI[lang].chemicals, values: chemicals, english: lang === "en" },
    { label: UI[lang].amounts, values: facts.amounts, english: false },
    { label: UI[lang].how, values: how, english: false },
  ].filter((row) => row.values.length > 0);

  return (
    <article
      lang={lang}
      className={`rounded-xl border overflow-hidden ${
        isTop ? "border-[var(--success)] border-2 bg-[var(--answer-bg)]" : "border-[var(--border)] bg-[var(--card)]"
      }`}
    >
      <header className="px-4 pt-4 pb-3 sm:px-5 space-y-1">
        <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
          {isTop && <h3 className="text-base font-bold text-[var(--text)]">{UI[lang].best}</h3>}
          {group.size > 1 && <span className="text-sm font-semibold text-[var(--success)]">{s.search.count(group.size)}</span>}
          {group.stale && <span className="px-2 py-0.5 rounded-md bg-red-700 text-white text-xs font-bold">{s.search.old}</span>}
        </div>
        {topic && <p className="text-xl font-bold leading-snug text-[var(--text)] break-words">{topic}</p>}
        {queryText && (
          <p className="text-sm text-[var(--text-muted)] break-words">
            {UI[lang].askedFor}: {tidy(queryText)}
          </p>
        )}
      </header>

      <HazardNote found={found} />

      {!noDose && rows.length > 0 && (
        <section className="border-t border-[var(--border)] bg-[var(--card)] px-4 py-3 sm:px-5">
          <h4 className="text-sm font-bold text-[var(--text)] mb-2">{UI[lang].named}</h4>
          <dl className="space-y-2">
            {rows.map((row) => (
              <div key={row.label} className="grid grid-cols-[6.5rem_minmax(0,1fr)] sm:grid-cols-[9rem_minmax(0,1fr)] gap-3 items-baseline">
                <dt className="text-sm text-[var(--text-muted)]">{row.label}</dt>
                <dd lang={row.english ? "en" : lang} className="text-lg font-bold leading-snug text-[var(--text)] break-words">
                  {row.values.map((value) => (
                    <span key={value} className="block">{value}</span>
                  ))}
                </dd>
              </div>
            ))}
          </dl>
          {facts.names.some((n) => n.name.startsWith("NPK")) && <p className="mt-2 text-xs text-[var(--text-muted)]">{UI[lang].npk}</p>}
          <p className="mt-2 text-xs text-[var(--text-muted)]">{UI[lang].check}</p>
        </section>
      )}

      <section className="border-t border-[var(--border)] px-4 py-3 sm:px-5 space-y-2">
        <h4 className="text-sm font-bold text-[var(--text)]">
          {answerLang === "mr" && lang !== "mr" ? UI[lang].inMarathi : UI[lang].advisor}
        </h4>
        <ExpandableText
          key={String(original)}
          short={short}
          text={shown}
          textLang={textLang}
          className={`leading-relaxed text-[var(--text)] ${isTop ? "text-lg" : "text-base"}`}
        >
          {original ? <span className="whitespace-pre-wrap">{answerText}</span> : <AnswerText text={clean} found={found} />}
        </ExpandableText>
      </section>

      {sprayed && <SafetyNote />}

      <footer className="border-t border-[var(--border)] px-4 py-2.5 sm:px-5 flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
        <p className="text-xs text-[var(--text-muted)] break-words">{meta.join(", ")}</p>
        {!noDose && <ShareButton answer={clean} year={group.yearLast} cautions={found.map((h) => h.name)} />}
        {clean !== answerText.trim() && (
          <button type="button" onClick={() => setOriginal((v) => !v)} className="text-xs underline underline-offset-4 py-1 text-[var(--text-muted)] cursor-pointer">
            {original ? UI[lang].tidy : UI[lang].original}
          </button>
        )}
      </footer>
    </article>
  );
}
