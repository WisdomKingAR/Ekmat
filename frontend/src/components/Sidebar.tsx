import { useState } from "react";
import { MessageSquare, RotateCcw, ThumbsUp } from "lucide-react";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";

interface SidebarProps {
  onDifferentQuestion: () => void;
  onSearchAgain: () => void;
}

export function Sidebar({ onDifferentQuestion, onSearchAgain }: SidebarProps) {
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [helpful, setHelpful] = useState<boolean | null>(null);
  const [comment, setComment] = useState("");
  const [saved, setSaved] = useState(false);
  const { lang } = useLang();
  const s = getStrings(lang);

  function handleSaveFeedback(e: React.FormEvent) {
    e.preventDefault();
    const entry = {
      helpful,
      comment: comment.trim(),
      at: new Date().toISOString(),
    };
    const prev = JSON.parse(localStorage.getItem("fqf_feedback") ?? "[]");
    localStorage.setItem("fqf_feedback", JSON.stringify([...prev, entry]));
    setSaved(true);
    setTimeout(() => {
      setFeedbackOpen(false);
      setSaved(false);
      setHelpful(null);
      setComment("");
    }, 1200);
  }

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

          <button
            type="button"
            onClick={() => setFeedbackOpen(true)}
            className="w-full flex items-center gap-3 p-2.5 rounded-lg hover:bg-[var(--border)]/40 text-left text-[var(--text)] cursor-pointer"
          >
            <span className="w-7 h-7 rounded-full border border-[var(--text)]/40 flex items-center justify-center shrink-0">
              <ThumbsUp className="w-3.5 h-3.5" aria-hidden="true" />
            </span>
            <span lang={lang}>{s.search.giveFeedback}</span>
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

      {feedbackOpen && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={s.search.feedbackTitle}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
        >
          <form
            onSubmit={handleSaveFeedback}
            className="card-surface w-full max-w-sm p-5 space-y-4"
          >
            <h3 lang={lang} className="text-lg font-bold text-[var(--text)]">
              {s.search.feedbackTitle}
            </h3>

            {saved ? (
              <p lang={lang} className="text-sm font-semibold text-[var(--success)]">
                {s.search.feedbackSaved}
              </p>
            ) : (
              <>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => setHelpful(true)}
                    className={`flex-1 py-2 rounded-lg border text-sm font-semibold cursor-pointer ${
                      helpful === true
                        ? "bg-[var(--success)] text-white border-[var(--success)]"
                        : "border-[var(--border)] text-[var(--text)]"
                    }`}
                  >
                    {s.search.feedbackHelpful}
                  </button>
                  <button
                    type="button"
                    onClick={() => setHelpful(false)}
                    className={`flex-1 py-2 rounded-lg border text-sm font-semibold cursor-pointer ${
                      helpful === false
                        ? "bg-red-700 text-white border-red-700"
                        : "border-[var(--border)] text-[var(--text)]"
                    }`}
                  >
                    {s.search.feedbackNotHelpful}
                  </button>
                </div>

                <textarea
                  rows={3}
                  lang={lang}
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  placeholder={s.search.feedbackCommentPlaceholder}
                  className="w-full rounded-lg border border-[var(--border)] bg-[var(--bg)] p-2.5 text-sm text-[var(--text)] focus:outline-none focus:border-[var(--accent)]"
                />

                <div className="flex justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => setFeedbackOpen(false)}
                    className="px-4 py-2 rounded-lg border border-[var(--border)] text-sm font-semibold text-[var(--text)] cursor-pointer"
                  >
                    {s.search.feedbackCancel}
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 rounded-lg bg-[var(--btn-bg)] text-[var(--btn-text)] text-sm font-bold cursor-pointer"
                  >
                    {s.search.feedbackSubmit}
                  </button>
                </div>
              </>
            )}
          </form>
        </div>
      )}
    </aside>
  );
}
