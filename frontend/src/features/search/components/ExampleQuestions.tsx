import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import { EXAMPLE_QUERIES } from "../examples";

interface ExampleQuestionsProps {
  onPick: (query: string) => void;
  /** true on the dark hero */
  onDark?: boolean;
}

export function ExampleQuestions({ onPick, onDark = false }: ExampleQuestionsProps) {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <div className="space-y-2">
      <p lang={lang} className={`text-sm font-semibold ${onDark ? "text-[#F3E9D2]" : "text-[var(--text-muted)]"}`}>
        {s.search.examples}
      </p>
      <div className="flex flex-wrap gap-2">
        {EXAMPLE_QUERIES.map((query) => (
          <button
            key={query}
            type="button"
            onClick={() => onPick(query)}
            className={`px-3 py-1.5 rounded-2xl border text-sm text-left cursor-pointer ${
              onDark
                ? "border-[#F3E9D2]/30 bg-[#12100A]/60 text-[#F3E9D2] hover:border-[#E9BC55]"
                : "border-[var(--border)] bg-[var(--card)] text-[var(--text)] hover:border-[var(--accent)]"
            }`}
          >
            {query}
          </button>
        ))}
      </div>
    </div>
  );
}
