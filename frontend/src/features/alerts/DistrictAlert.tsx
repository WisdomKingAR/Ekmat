// What farmers in the district usually called about in this month of past years. Counted from the
// stored call records by backend/scripts/district_alerts.py. It is not a live outbreak warning.
import { useState } from "react";
import { MapPin } from "lucide-react";
import { displayName } from "../../i18n/names";
import { useLang } from "../../i18n/useLang";
import alerts from "./alerts.json";
import { DISTRICTS, nearestDistrict } from "./districts";

type Lang = "mr" | "hi" | "en";

const data = alerts as unknown as {
  calls: number;
  crops: Record<string, [string, string, string]>;
  problems: Record<string, [string, string, string]>;
  districts: Record<string, Record<string, [string, string, number][]>>;
};

const TEXT = {
  mr: { open: "माझ्या भागात या महिन्यात काय?", finding: "जागा शोधत आहे…", choose: "जिल्हा निवडा", denied: "जागा मिळाली नाही. जिल्हा निवडा.", usual: "या महिन्यात येथील शेतकरी सहसा याबद्दल फोन करतात:", calls: (n: number) => `${n} कॉल`, none: "या जिल्ह्यासाठी या महिन्यात पुरेसे कॉल नाहीत.", note: "मागील वर्षांच्या कॉलची मोजणी आहे, आत्ताच्या रोगाचा इशारा नाही. तुमची जागा फोनबाहेर जात नाही.", ask: (c: string, p: string) => `${c} पिकावरील ${p} नियंत्रण कसे करावे?` },
  hi: { open: "मेरे इलाके में इस महीने क्या?", finding: "जगह ढूंढ रहे हैं…", choose: "जिला चुनें", denied: "जगह नहीं मिली। जिला चुनें।", usual: "इस महीने यहाँ के किसान आम तौर पर इनके बारे में फोन करते हैं:", calls: (n: number) => `${n} कॉल`, none: "इस जिले के लिए इस महीने पर्याप्त कॉल नहीं हैं।", note: "यह पिछले सालों के कॉल की गिनती है, अभी के प्रकोप की चेतावनी नहीं। आपकी जगह फोन से बाहर नहीं जाती।", ask: (c: string, p: string) => `${c} में ${p} का नियंत्रण कैसे करें?` },
  en: { open: "What should I watch for near me?", finding: "Finding your district…", choose: "Choose district", denied: "Location not available. Choose your district.", usual: "In this month, farmers here usually call about:", calls: (n: number) => `${n} calls`, none: "Too few calls for this district in this month.", note: "Counted from past years' calls. It is not a live outbreak warning. Your location stays on your phone.", ask: (c: string, p: string) => `How to control ${p} in ${c}?` },
} as const;

const AT: Record<Lang, number> = { mr: 0, hi: 1, en: 2 };

export function DistrictAlert({ onAsk }: { onAsk: (question: string) => void }) {
  const { lang } = useLang();
  const t = TEXT[lang];
  const [open, setOpen] = useState(false);
  const [finding, setFinding] = useState(false);
  const [district, setDistrict] = useState("");
  const [denied, setDenied] = useState(false);
  const month = new Date().getMonth() + 1;
  const monthName = new Date().toLocaleDateString(`${lang}-IN`, { month: "long" });
  const items = data.districts[district]?.[String(month)] ?? [];

  function locate() {
    setOpen(true);
    setDenied(false);
    if (!navigator.geolocation) return setDenied(true);
    setFinding(true);
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        const found = nearestDistrict(coords.latitude, coords.longitude);
        setFinding(false);
        if (found) setDistrict(found);
        else setDenied(true);
      },
      () => {
        setFinding(false);
        setDenied(true);
      },
      { timeout: 8000, maximumAge: 600000 },
    );
  }

  if (!open) {
    return (
      <button
        type="button"
        lang={lang}
        onClick={locate}
        className="inline-flex items-center gap-2 rounded-full border border-[#E9BC55] px-4 py-2.5 text-sm font-bold text-[#E9BC55] cursor-pointer hover:bg-[#E9BC55]/10"
      >
        <MapPin className="w-4 h-4" aria-hidden="true" />
        {t.open}
      </button>
    );
  }

  return (
    <section lang={lang} aria-live="polite" className="space-y-3 rounded-xl border border-[#E9BC55]/50 bg-[#12100A]/80 p-4 text-[#F3E9D2]">
      <div className="flex flex-wrap items-center gap-2">
        <MapPin className="w-4 h-4 text-[#E9BC55]" aria-hidden="true" />
        <select
          value={district}
          onChange={(e) => setDistrict(e.target.value)}
          aria-label={t.choose}
          className="rounded-md border border-[#F3E9D2]/30 bg-[#1B1A0F] px-2 py-1.5 text-sm font-bold text-[#F3E9D2]"
        >
          <option value="">{t.choose}</option>
          {Object.keys(DISTRICTS).map((d) => (
            <option key={d} value={d}>
              {lang === "en" ? d.charAt(0) + d.slice(1).toLowerCase() : displayName(d, lang)}
            </option>
          ))}
        </select>
        <span className="text-sm font-bold">{monthName}</span>
      </div>

      {finding && <p className="text-sm">{t.finding}</p>}
      {denied && !district && <p className="text-sm">{t.denied}</p>}
      {district && items.length === 0 && <p className="text-sm">{t.none}</p>}
      {district && items.length > 0 && (
        <>
          <p className="text-sm">{t.usual}</p>
          <ul className="space-y-2">
            {items.map(([crop, problem, calls]) => {
              const c = data.crops[crop][AT[lang]];
              const p = data.problems[problem][AT[lang]];
              return (
                <li key={`${crop}-${problem}`}>
                  <button
                    type="button"
                    onClick={() => onAsk(t.ask(c, p))}
                    className="flex w-full items-baseline justify-between gap-3 rounded-lg bg-[#F3E9D2] px-3 py-2.5 text-left text-[#1F1A12] cursor-pointer hover:bg-white"
                  >
                    <span className="text-base font-bold">
                      {c}: {p}
                    </span>
                    <span className="shrink-0 text-xs">{t.calls(calls)}</span>
                  </button>
                </li>
              );
            })}
          </ul>
        </>
      )}
      <p className="text-xs text-[#F3E9D2]/70">{t.note}</p>
    </section>
  );
}
