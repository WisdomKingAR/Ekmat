import { useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";

interface ExpandableTextProps {
  text: string;
  textLang?: string;
  className?: string;
  children?: ReactNode;
  /** Show only two lines until asked. */
  short?: boolean;
}

/** Plain text exactly as received. Long text is clamped, always with a visible show more button. */
export function ExpandableText({ text, textLang, className = "", children, short }: ExpandableTextProps) {
  const [expanded, setExpanded] = useState(false);
  const [overflows, setOverflows] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const { lang } = useLang();
  const s = getStrings(lang);

  useLayoutEffect(() => {
    const el = ref.current;
    if (!el || expanded) return;
    const check = () => setOverflows(el.scrollHeight > el.clientHeight + 1);
    check();
    const observer = new ResizeObserver(check);
    observer.observe(el);
    document.fonts?.ready.then(check);
    return () => observer.disconnect();
  }, [text, expanded]);

  return (
    <div>
      <div
        ref={ref}
        lang={textLang}
        className={`break-words ${children ? "" : "whitespace-pre-wrap"} ${expanded ? "" : short ? "line-clamp-2" : "line-clamp-6"} ${className}`}
      >
        {children ?? text}
      </div>
      {(overflows || expanded) && (
        <button
          type="button"
          onClick={() => setExpanded((e) => !e)}
          aria-expanded={expanded}
          lang={lang}
          className="mt-1 text-sm font-bold underline underline-offset-4 text-[var(--text)] cursor-pointer"
        >
          {expanded ? s.common.showLess : s.common.showMore}
        </button>
      )}
    </div>
  );
}
