// Fixed warning text typed by the team, shown when safety.ts finds a listed pesticide. Nothing here
// is translated or generated at run time.
import { useLang } from "../../../i18n/useLang";
import type { Hazard } from "../safety";

type Lang = "mr" | "hi" | "en";

const TEXT = {
  mr: {
    banned: (c: string) => `वापरू नका: ${c} वर भारतात बंदी आहे.`,
    restricted: (c: string) => `सावधान: ${c} च्या वापरावर निर्बंध आहेत.`,
    mono: "36% SL प्रकार बंद केला आहे आणि भाजीपाल्यावर बंदी आहे.",
    carbo: "फक्त 3% CG दाणेदार प्रकाराला परवानगी आहे.",
    farm: "शेतीत वापरावर बंदी आहे.",
    seed: "फक्त बीजप्रक्रियेसाठी परवानगी आहे.",
    crop: "या पिकावर बंदी आहे.",
    ask: "हे जुने उत्तर आहे. कृषी अधिकाऱ्यांना विचारा किंवा किसान कॉल सेंटरला फोन करा:",
  },
  hi: {
    banned: (c: string) => `इस्तेमाल न करें: ${c} भारत में प्रतिबंधित है।`,
    restricted: (c: string) => `सावधान: ${c} के उपयोग पर रोक-टोक है।`,
    mono: "36% SL रूप बंद है और सब्जियों पर प्रतिबंध है।",
    carbo: "केवल 3% CG दानेदार रूप की अनुमति है।",
    farm: "खेती में उपयोग पर प्रतिबंध है।",
    seed: "केवल बीज उपचार के लिए अनुमति है।",
    crop: "इस फसल पर प्रतिबंध है।",
    ask: "यह पुराना उत्तर है। कृषि अधिकारी से पूछें या किसान कॉल सेंटर को फोन करें:",
  },
  en: {
    banned: (c: string) => `Do not use: ${c} is banned in India.`,
    restricted: (c: string) => `Caution: ${c} is a restricted pesticide.`,
    mono: "The 36% SL form is withdrawn, and it is banned on vegetables.",
    carbo: "Only the 3% CG granule form is allowed.",
    farm: "It is banned for farm use.",
    seed: "It is allowed only for seed treatment.",
    crop: "It is banned on this crop.",
    ask: "This is an old answer. Ask your agriculture officer or call the Kisan Call Centre:",
  },
};

const NOTES: Record<string, "mono" | "carbo" | "farm" | "seed"> = {
  Monocrotophos: "mono", Carbofuran: "carbo", Fenitrothion: "farm", DDT: "farm", Captafol: "seed",
};

/** "थिमेट (Phorate)": the advisor's word first, then the name on the official list. */
const label = (h: Hazard) => (h.word.toLowerCase() === h.name.split(" ")[0].toLowerCase() ? h.name : `${h.word} (${h.name})`);

const ABOUT = {
  mr: "तुम्ही विचारलेल्या औषधाबद्दल. कृषी अधिकाऱ्यांना विचारा किंवा किसान कॉल सेंटरला फोन करा:",
  hi: "आपने जिस दवा के बारे में पूछा है। कृषि अधिकारी से पूछें या किसान कॉल सेंटर को फोन करें:",
  en: "This is about the chemical you asked about. Ask your agriculture officer or call the Kisan Call Centre:",
};

/** asked: the warning is about the farmer's own question, not about a stored answer. */
export function HazardNote({ found, asked = false }: { found: Hazard[]; asked?: boolean }) {
  const { lang } = useLang();
  const t = TEXT[lang];
  if (found.length === 0) return null;
  const banned = found.filter((h) => h.level === "banned");
  const restricted = found.filter((h) => h.level === "restricted");
  // A ban is shown in all three languages, the farmer's first, so nobody at home can miss it.
  const order: Lang[] = [lang, ...(["mr", "hi", "en"] as const).filter((l) => l !== lang)];

  return (
    <div
      role="alert"
      lang={lang}
      className={`border-t-2 px-4 py-3 sm:px-5 space-y-2 text-sm text-[var(--text)] ${
        banned.length ? "border-[var(--danger)] bg-[var(--danger-bg)]" : "border-[var(--border)] bg-[var(--caution-bg)]"
      }`}
    >
      {banned.map((h) => (
        <div key={h.name} className="space-y-0.5">
          {order.map((l, i) => (
            <p key={l} lang={l} className={i === 0 ? "text-lg font-bold leading-snug text-[var(--danger)]" : "font-semibold text-[var(--danger)]"}>
              {TEXT[l].banned(label(h))}
            </p>
          ))}
        </div>
      ))}
      {restricted.map((h) => (
        <p key={h.name} className="text-base">
          <strong>{t.restricted(label(h))}</strong> {t[NOTES[h.name] ?? "crop"]}
        </p>
      ))}
      <p>
        {asked ? ABOUT[lang] : t.ask}{" "}
        <a href="tel:18001801551" className="font-bold underline underline-offset-4 whitespace-nowrap">
          1800-180-1551
        </a>
      </p>
    </div>
  );
}
