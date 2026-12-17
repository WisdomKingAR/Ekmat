import { useEffect, useState } from "react";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";
import type { ApiError } from "../../../lib/apiClient";

/** Seconds left before a rate limited search may be retried. */
function useCountdown(seconds: number) {
  const [left, setLeft] = useState(seconds);
  useEffect(() => {
    const end = Date.now() + seconds * 1000;
    setLeft(seconds);
    if (seconds <= 0) return;
    const timer = setInterval(() => {
      const next = Math.max(0, Math.ceil((end - Date.now()) / 1000));
      setLeft(next);
      if (next === 0) clearInterval(timer);
    }, 250);
    return () => clearInterval(timer);
  }, [seconds]);
  return left;
}

export function SearchError({ error, onRetry }: { error: ApiError; onRetry: () => void }) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const left = useCountdown(
    error.code === "RATE_LIMITED" ? (error.details.retryAfterSeconds ?? 60) : 0
  );

  return (
    <div role="alert" lang={lang} className="card-surface p-5 border-red-600 space-y-3">
      <p className="text-base font-bold text-red-600">{s.errors[error.code] ?? s.errors.SERVER_ERROR}</p>
      {left > 0 && (
        <p aria-live="off" className="text-sm text-[var(--text-muted)]">
          {s.search.retryIn(left)}
        </p>
      )}
      {error.code !== "VALIDATION_ERROR" && (
        <button
          type="button"
          onClick={onRetry}
          disabled={left > 0}
          className="px-5 py-2 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] text-sm font-bold cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {s.common.retry}
        </button>
      )}
    </div>
  );
}
