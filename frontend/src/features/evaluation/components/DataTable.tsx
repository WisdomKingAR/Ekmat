import type { ReactNode } from "react";

export function DataTable({ head = [], rows }: { head?: ReactNode[]; rows: ReactNode[][] }) {
  return (
    <div className="card-surface overflow-x-auto">
      <table className="w-full text-left border-collapse text-sm">
        {head.length > 0 && (
          <thead>
            <tr className="border-b border-[var(--border)] bg-[var(--border)]/35">
              {head.map((cell, i) => (
                <th key={i} className="p-2 sm:p-3 font-bold">
                  {cell}
                </th>
              ))}
            </tr>
          </thead>
        )}
        <tbody>
          {rows.map((row, r) => (
            <tr key={r} className="border-b border-[var(--border)] last:border-b-0">
              {row.map((cell, i) => (
                <td key={i} className={`p-2 sm:p-3 ${i === 0 ? "font-semibold" : "text-[var(--text-muted)]"}`}>
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
