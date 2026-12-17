import type { ReactNode } from "react";

interface FeatureItemProps {
  icon: ReactNode;
  label: string;
}

export function FeatureItem({ icon, label }: FeatureItemProps) {
  return (
    <div className="flex items-center gap-2 text-sm font-medium text-[var(--text-muted)]">
      <span className="text-[var(--accent)] shrink-0" aria-hidden="true">
        {icon}
      </span>
      <span lang="mr">{label}</span>
    </div>
  );
}
