import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";

export function Skeleton() {
  const { lang } = useLang();
  return (
    <div className="space-y-4 animate-pulse" aria-busy="true" aria-label={getStrings(lang).common.loading}>
      {[1, 2].map((i) => (
        <div key={i} className="card-surface p-5 space-y-3">
          <div className="flex items-center gap-3">
            <div className="h-6 w-24 rounded-full bg-[var(--border)]" />
            <div className="h-5 w-32 rounded bg-[var(--border)]" />
          </div>
          <div className="h-4 w-full rounded bg-[var(--border)]" />
          <div className="h-4 w-3/4 rounded bg-[var(--border)]" />
        </div>
      ))}
    </div>
  );
}
