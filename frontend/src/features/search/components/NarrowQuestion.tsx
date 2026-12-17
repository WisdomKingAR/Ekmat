import { displayName } from "../../../i18n/names";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import type { Narrowing, NarrowingQuestion } from "../types";

const OTHER = {
  mr: "दुसरे पीक असल्यास त्याचे नाव लिहा.",
  hi: "दूसरी फसल हो तो उसका नाम लिखें।",
  en: "For another crop, type its name.",
};

interface NarrowQuestionProps {
  question: NarrowingQuestion;
  onAnswer: (item: Narrowing) => void;
  onSkip: () => void;
}

export function NarrowQuestion({ question, onAnswer, onSkip }: NarrowQuestionProps) {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <section lang={lang} className="card-surface p-5 space-y-3">
      <h2 className="text-lg font-bold text-[var(--text)]">{s.search.question[question.attribute]}</h2>
      <div className="flex flex-wrap gap-2">
        {question.options.map((option) => (
          <button
            key={option.value}
            type="button"
            onClick={() => onAnswer({ attribute: question.attribute, value: option.value })}
            className="max-w-full break-words text-left px-4 py-2 rounded-2xl border border-[var(--border)] bg-[var(--bg)] text-[var(--text)] text-sm font-semibold cursor-pointer hover:border-[var(--accent)]"
          >
            <span>{displayName(option.labelEn, lang).replace(/\s*\(.*\)/, "")}</span>{option.count > 0 && ` (${option.count})`}
          </button>
        ))}
      </div>
      {question.attribute === "cropId" && <p className="text-sm text-[var(--text-muted)]">{OTHER[lang]}</p>}
      <button
        type="button"
        onClick={onSkip}
        className="text-sm font-bold underline underline-offset-4 text-[var(--text-muted)] cursor-pointer"
      >
        {s.search.skip}
      </button>
    </section>
  );
}
