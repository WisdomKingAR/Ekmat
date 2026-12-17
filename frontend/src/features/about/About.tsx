import { useState } from "react";
import { Check, Copy } from "lucide-react";
import { getStrings } from "../../i18n/strings";
import { useLang } from "../../i18n/useLang";

/* Official names, kept in English in every language. */
const DATASET = "District wise and month wise queries of farmers in Kisan Call Centre (KCC)";
const LICENCE = "National Data Sharing and Accessibility Policy (NDSAP)";

export function About() {
  const [copied, setCopied] = useState(false);
  const { lang } = useLang();
  const s = getStrings(lang);

  function copyLicence() {
    navigator.clipboard?.writeText(LICENCE);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <div lang={lang} className="relative w-full min-h-[calc(100vh-4rem)] overflow-hidden px-6 md:px-10 py-8">
      <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
        <div className="md:col-span-8 space-y-6 z-10">
          <h1 className="text-3xl md:text-4xl font-bold text-[var(--text)]">
            {s.about.heading}
          </h1>

          <section className="space-y-3 pb-5 border-b border-[var(--border)]">
            <h2 className="text-xl font-bold text-[var(--text)]">
              {s.about.kccTitle}
            </h2>
            <p lang="en" className="text-base font-semibold text-[var(--text)]">
              {DATASET}
            </p>
            <p className="text-base text-[var(--text-muted)]">
              {s.about.kccBody}
            </p>
            <div className="flex flex-wrap items-center gap-2 pt-1">
              <span className="inline-flex items-center px-3.5 py-1.5 rounded-lg bg-[var(--accent)]/40 text-[var(--text)] text-sm font-bold">
                {s.about.licence}: {LICENCE}
              </span>
              <button
                type="button"
                onClick={copyLicence}
                aria-label={s.about.copyLicence}
                className="p-2 rounded-lg border border-[var(--border)] bg-[var(--card)] text-[var(--text)] hover:opacity-80 cursor-pointer"
              >
                {copied ? <Check className="w-4 h-4 text-[var(--success)]" /> : <Copy className="w-4 h-4" />}
              </button>
              {copied && (
                <span className="text-xs font-semibold text-[var(--success)]">
                  {s.about.copied}
                </span>
              )}
            </div>
          </section>

          <section className="space-y-2 pb-5 border-b border-[var(--border)]">
            <h2 className="text-xl font-bold text-[var(--text)]">
              {s.about.modelTitle}
            </h2>
            <p className="text-base text-[var(--text-muted)]">
              {s.about.modelBody}
            </p>
            <ul className="list-disc pl-5 space-y-1.5 text-base text-[var(--text-muted)]">
              {s.about.modelCalls.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </section>

          <section className="space-y-2">
            <h2 className="text-xl font-bold text-[var(--text)]">
              {s.about.limitsTitle}
            </h2>
            <ul className="list-disc pl-5 space-y-1.5 text-base text-[var(--text-muted)]">
              {s.about.limits.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </section>
        </div>

        <div className="md:col-span-4 flex justify-center md:justify-end pt-4 md:pt-8 z-10">
          <svg viewBox="0 0 240 200" fill="none" className="w-64 h-56" aria-hidden="true">
            <ellipse cx="120" cy="155" rx="85" ry="22" fill="#7A5210" opacity="0.22" />
            <path d="M45 155 Q120 115 195 155 Z" fill="#6E4726" />
            <path d="M65 155 Q120 128 175 155 Z" fill="#523319" />
            <path d="M120 140 V72" stroke="#3B6E33" strokeWidth="5" strokeLinecap="round" />
            <path d="M120 96 C95 92 78 76 74 58 C95 58 112 72 120 96 Z" fill="#5E9448" stroke="#2F6B2F" strokeWidth="2" />
            <path d="M120 82 C145 78 164 62 168 44 C146 44 128 58 120 82 Z" fill="#74AB5A" stroke="#2F6B2F" strokeWidth="2" />
            <path d="M120 72 C110 52 114 34 126 24 C134 38 130 56 120 72 Z" fill="#8BC36E" stroke="#2F6B2F" strokeWidth="2" />
          </svg>
        </div>
      </div>

      <svg
        viewBox="0 0 600 90"
        preserveAspectRatio="none"
        className="absolute bottom-0 right-0 w-1/2 h-20 pointer-events-none opacity-45"
        aria-hidden="true"
      >
        <path d="M0 90 Q240 20 600 40 L600 90 Z" fill="#DFC79A" />
      </svg>
    </div>
  );
}
