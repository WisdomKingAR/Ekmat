// Layout only: the advisor's words are never changed. Stray bullets and spacing are tidied,
// and quantities are set in bold so a dose is easy to find.
import { Fragment } from "react";
import type { Hazard } from "../safety";

const NUM = "[0-9०-९]+(?:[.,][0-9०-९]+)?";
const UNIT = "(?:ग्रॅम|ग्रॉम|ग्राम|किलो|मि\\.?लि\\.?|मिली|मिलि|लिटर|लीटर|टक्के|gm|gram|kg|ml|litre|liter|lit)";
const QUANTITY = new RegExp(`(${NUM}\\s*${UNIT}(?:\\s*/\\s*${NUM}\\s*${UNIT})?)`, "gi");

function lines(text: string): string[] {
  return text
    // New line at a sentence end, a semicolon, or before an alternative. Only breaks move, never words.
    .replace(/([।;])\s*/g, "$1\n")
    .replace(/(?<![0-9०-९])\s+(?=(?:किंवा|अथवा)\s)/g, "\n")
    .split("\n")
    .map((line) => line.replace(/[\t ]+/g, " ").replace(/ {2,}/g, " ").replace(/^\s*(?:⦁|•|-{1,})\s*/, "").trim())
    .filter(Boolean);
}

const escape = (word: string) => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** Marks the listed pesticides where the advisor wrote them. The words are not changed. */
function marked(line: string, found: Hazard[]) {
  if (found.length === 0) return line;
  const rx = new RegExp(`(${found.map((h) => escape(h.word)).join("|")})`, "g");
  return line.split(rx).map((part, i) => {
    if (i % 2 === 0) return part;
    const banned = found.some((h) => h.word === part && h.level === "banned");
    return (
      <mark
        key={i}
        className={`rounded px-1 font-bold ${banned ? "bg-[var(--danger)] text-[var(--danger-bg)]" : "bg-[var(--caution-bg)] text-[var(--text)] underline"}`}
      >
        {part}
      </mark>
    );
  });
}

export function AnswerText({ text, found = [] }: { text: string; found?: Hazard[] }) {
  return (
    <>
      {lines(text).map((line, i) => (
        <span key={i} className="block mb-2 last:mb-0">
          {line.split(QUANTITY).map((part, j) =>
            j % 2 === 1 ? <strong key={j} className="font-bold">{part}</strong> : <Fragment key={j}>{marked(part, found)}</Fragment>,
          )}
        </span>
      ))}
    </>
  );
}
