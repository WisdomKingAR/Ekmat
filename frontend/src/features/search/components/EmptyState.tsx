import { RotateCcw } from "lucide-react";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import { OfficialLinks } from "./OfficialLinks";

interface EmptyStateProps {
  query: string;
  onRetry: () => void;
}

export function EmptyState({ query, onRetry }: EmptyStateProps) {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <section className="relative w-full min-h-[32rem] rounded-xl overflow-hidden flex flex-col items-center justify-center px-6 pb-36 text-center">
      <div className="max-w-lg mx-auto space-y-4 z-10">
        <div className="flex justify-center">
          <svg viewBox="0 0 160 120" fill="none" className="w-40 h-32" aria-hidden="true">
            <circle cx="64" cy="52" r="34" fill="#E5EFE2" stroke="#5E5343" strokeWidth="5" />
            <path
              d="M64 72V44M64 54c-8-2-14-8-14-16 8 0 14 6 14 16Zm0-6c8-2 14-8 14-16-8 0-14 6-14 16Z"
              fill="#4C7A3D"
              stroke="#2F6B2F"
              strokeWidth="2"
            />
            <line x1="38" y1="78" x2="16" y2="102" stroke="#5E5343" strokeWidth="8" strokeLinecap="round" />
            <g transform="translate(86, 40)">
              <path d="M32 6 L60 54 Q62 58 57 58 L7 58 Q2 58 4 54 Z" fill="#E9B949" stroke="#B6831B" strokeWidth="2.5" />
              <rect x="29" y="22" width="6" height="18" rx="3" fill="#1F1A12" />
              <circle cx="32" cy="48" r="3.5" fill="#1F1A12" />
            </g>
          </svg>
        </div>

        <h1 lang={lang} className="text-3xl md:text-4xl font-bold text-[var(--text)]">
          {s.noResults.heading}
        </h1>

        <p lang={lang} className="text-base md:text-lg text-[var(--text-muted)]">
          {s.noResults.subtext}
        </p>

        <p lang={lang} className="text-sm text-[var(--text-muted)]">
          {s.noResults.scope}
        </p>

        <div className="flex justify-center">
          <OfficialLinks query={query} />
        </div>

        <div className="pt-2">
          <button
            type="button"
            onClick={onRetry}
            className="inline-flex items-center gap-2 px-8 py-3 rounded-full bg-[var(--accent)] text-[#1F1A12] font-bold text-base shadow-sm cursor-pointer hover:opacity-90"
          >
            <RotateCcw className="w-4 h-4" aria-hidden="true" />
            <span lang={lang}>{s.noResults.button}</span>
          </button>
        </div>
      </div>

      <div
        className="absolute bottom-0 inset-x-0 h-32 pointer-events-none"
        style={{
          maskImage: "linear-gradient(to bottom, transparent 0%, black 45%)",
          WebkitMaskImage: "linear-gradient(to bottom, transparent 0%, black 45%)",
        }}
      >
        <svg viewBox="0 0 1440 120" preserveAspectRatio="none" className="w-full h-full" aria-hidden="true">
          <path d="M0 60 Q360 20 720 56 T1440 42 L1440 120 L0 120 Z" fill="#89A86A" opacity="0.55" />
          <path d="M0 84 Q420 54 880 82 T1440 70 L1440 120 L0 120 Z" fill="#2F6B2F" opacity="0.85" />
          <g transform="translate(1240, 48)">
            <rect x="0" y="14" width="30" height="18" fill="#D4B483" rx="1" />
            <polygon points="-4,14 15,2 34,14" fill="#7A5210" />
            <rect x="12" y="21" width="6" height="11" fill="#5C3D2E" />
          </g>
        </svg>
      </div>
    </section>
  );
}
