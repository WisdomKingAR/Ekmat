import { MessageSquare, RotateCcw } from "lucide-react";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";

interface SidebarProps {
  onDifferentQuestion: () => void;
  onSearchAgain: () => void;
}

export function Sidebar({ onDifferentQuestion, onSearchAgain }: SidebarProps) {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <aside className="flex flex-col justify-between h-full bg-[var(--bg)]">
      <div className="p-6 space-y-4">
        <h2 lang={lang} className="text-lg font-bold text-[var(--text)]">
          {s.search.sidebarTitle}
        </h2>

        <div className="space-y-2 text-sm">
          <button
            type="button"
            onClick={onDifferentQuestion}
            className="w-full flex items-center gap-3 p-2.5 rounded-lg hover:bg-[var(--border)]/40 text-left text-[var(--text)] cursor-pointer"
          >
            <span className="w-7 h-7 rounded-full border border-[var(--text)]/40 flex items-center justify-center shrink-0">
              <MessageSquare className="w-3.5 h-3.5" aria-hidden="true" />
            </span>
            <span lang={lang}>{s.search.differentQuestion}</span>
          </button>

          <button
            type="button"
            onClick={onSearchAgain}
            className="w-full flex items-center gap-3 p-2.5 rounded-lg hover:bg-[var(--border)]/40 text-left text-[var(--text)] cursor-pointer"
          >
            <span className="w-7 h-7 rounded-full border border-[var(--text)]/40 flex items-center justify-center shrink-0">
              <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
            </span>
            <span lang={lang}>{s.search.searchAgain}</span>
          </button>
        </div>
      </div>

      <div
        className="w-full h-36 pointer-events-none"
        style={{
          maskImage: "linear-gradient(to bottom, transparent 0%, black 35%)",
          WebkitMaskImage: "linear-gradient(to bottom, transparent 0%, black 35%)",
        }}
      >
        <svg viewBox="0 0 400 120" preserveAspectRatio="none" className="w-full h-full block" aria-hidden="true">
          <path d="M0 60 Q120 25 240 55 T400 40 L400 120 L0 120 Z" fill="#89A86A" opacity="0.6" />
          <path d="M0 82 Q140 52 280 78 T400 66 L400 120 L0 120 Z" fill="#2F6B2F" opacity="0.85" />
          <g transform="translate(290, 44)">
            <rect x="0" y="14" width="28" height="16" fill="#D4B483" rx="1" />
            <polygon points="-3,14 14,2 31,14" fill="#7A5210" />
            <rect x="11" y="20" width="6" height="10" fill="#5C3D2E" />
          </g>
        </svg>
      </div>
    </aside>
  );
}
