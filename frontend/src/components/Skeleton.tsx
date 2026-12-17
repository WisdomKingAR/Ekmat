export function Skeleton() {
  return (
    <div className="space-y-4 animate-pulse" aria-busy="true" aria-label="Loading">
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
