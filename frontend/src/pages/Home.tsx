import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Database, ShieldCheck, Sprout } from "lucide-react";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";
import { SearchBar } from "../features/search/components/SearchBar";
import { ExampleQuestions } from "../features/search/components/ExampleQuestions";
import { DistrictAlert } from "../features/alerts/DistrictAlert";

interface HomeProps {
  dark: boolean;
}

export function Home({ dark }: HomeProps) {
  const [query, setQuery] = useState("");
  const navigate = useNavigate();
  const { lang } = useLang();
  const s = getStrings(lang);

  function goToSearch(text: string) {
    const trimmed = text.trim();
    if (!trimmed) return;
    navigate(`/chat#q=${encodeURIComponent(trimmed)}`);
  }

  return (
    <section
      className="relative w-full min-h-[calc(100vh-4rem)] overflow-hidden flex items-center"
      style={{
        background:
          "linear-gradient(105deg, #12100A 0%, #1B1A0F 42%, #293618 78%, #34441F 100%)",
      }}
    >
      {/* Right-side farmer or wheat */}
      {dark ? (
        <div className="hidden md:flex absolute right-12 top-1/2 -translate-y-1/2 w-[380px] h-[380px] items-center justify-center pointer-events-none">
          <svg viewBox="0 0 280 260" fill="none" className="w-full h-full" aria-hidden="true">
            <defs>
              <radialGradient id="wg" cx="55%" cy="45%" r="50%">
                <stop offset="0%" stopColor="#E9BC55" stopOpacity="0.35" />
                <stop offset="100%" stopColor="#0F0D08" stopOpacity="0" />
              </radialGradient>
            </defs>
            <rect width="280" height="260" fill="url(#wg)" />
            <g stroke="#E9BC55" strokeWidth="2.2" strokeLinecap="round" fill="#E9BC55" fillOpacity="0.45">
              <path d="M140 245 Q155 150 190 55" fill="none" />
              <ellipse cx="182" cy="78" rx="6" ry="12" transform="rotate(-25 182 78)" />
              <ellipse cx="196" cy="84" rx="6" ry="12" transform="rotate(20 196 84)" />
              <ellipse cx="174" cy="102" rx="6" ry="12" transform="rotate(-25 174 102)" />
              <ellipse cx="190" cy="108" rx="6" ry="12" transform="rotate(20 190 108)" />
              <path d="M125 245 Q110 165 98 85" fill="none" />
              <ellipse cx="92" cy="102" rx="5" ry="11" transform="rotate(-28 92 102)" />
              <ellipse cx="106" cy="106" rx="5" ry="11" transform="rotate(18 106 106)" />
            </g>
          </svg>
        </div>
      ) : (
        <div
          className="hidden md:block absolute right-0 top-0 bottom-0 w-[52%] pointer-events-none"
          style={{
            maskImage:
              "linear-gradient(to right, transparent 0%, black 28%, black 100%), linear-gradient(to top, transparent 0%, black 22%, black 100%)",
            maskComposite: "intersect",
            WebkitMaskImage:
              "linear-gradient(to right, transparent 0%, black 28%, black 100%), linear-gradient(to top, transparent 0%, black 22%, black 100%)",
            WebkitMaskComposite: "source-in",
          }}
        >
          <img
            src="/images/farmer.jpg"
            alt={s.home.imageAlt}
            className="w-full h-full object-cover object-top"
          />
        </div>
      )}

      {/* Left content */}
      <div className="relative z-10 w-full max-w-7xl mx-auto px-6 py-12 pb-28">
        <div className="max-w-xl space-y-6">
          <h1 lang={lang} className="text-4xl md:text-5xl font-bold leading-[1.2] text-[#E9BC55]">
            {s.home.headingLine1}
            <br />
            {s.home.headingLine2}
          </h1>

          <p lang={lang} className="text-base md:text-lg text-[#F3E9D2]/90 leading-relaxed">
            {s.home.subtext}
          </p>

          <SearchBar
            value={query}
            onChange={setQuery}
            onSubmit={() => goToSearch(query)}
          />

          <DistrictAlert onAsk={goToSearch} />

          <ExampleQuestions onPick={goToSearch} onDark />

          <div className="flex flex-col sm:flex-row sm:flex-wrap sm:items-center gap-3 sm:gap-6 pt-2 text-[#F3E9D2]">
            <div className="flex items-center gap-2.5 sm:pr-6 sm:border-r sm:border-[#F3E9D2]/25">
              <Database className="w-5 h-5 text-[#E9BC55] shrink-0" aria-hidden="true" />
              <span lang={lang} className="text-sm font-medium leading-snug">
                {s.home.features[0][0]}
                <br />
                {s.home.features[0][1]}
              </span>
            </div>

            <div className="flex items-center gap-2.5 sm:pr-6 sm:border-r sm:border-[#F3E9D2]/25">
              <ShieldCheck className="w-5 h-5 text-[#E9BC55] shrink-0" aria-hidden="true" />
              <span lang={lang} className="text-sm font-medium leading-snug">
                {s.home.features[1][0]}
                <br />
                {s.home.features[1][1]}
              </span>
            </div>

            <div className="flex items-center gap-2.5">
              <Sprout className="w-5 h-5 text-[#E9BC55] shrink-0" aria-hidden="true" />
              <span lang={lang} className="text-sm font-medium leading-snug">
                {s.home.features[2][0]}
                <br />
                {s.home.features[2][1]}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom strip: gold curve, cream curve, and farm landscape */}
      <div className="absolute bottom-0 inset-x-0 h-20 pointer-events-none">
        <svg viewBox="0 0 1440 80" preserveAspectRatio="none" className="w-full h-full" aria-hidden="true">
          <path d="M0 62 Q420 28 860 56 T1440 24 L1440 80 L0 80 Z" fill="#FBF3E2" opacity="0.95" />
          <path d="M0 62 Q420 28 860 56 T1440 24" fill="none" stroke="#E9BC55" strokeWidth="2.5" />
          <path d="M520 80 Q820 42 1120 58 T1440 36 L1440 80 Z" fill="#4C7A3D" opacity="0.85" />
          <g transform="translate(1280, 26)">
            <rect x="0" y="14" width="30" height="18" fill="#D4B483" rx="1" />
            <polygon points="-4,14 15,2 34,14" fill="#7A5210" />
            <rect x="12" y="21" width="6" height="11" fill="#5C3D2E" />
          </g>
        </svg>
      </div>
    </section>
  );
}
