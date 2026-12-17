// Fixed warning text written by the team, shown when safety.ts finds a listed pesticide.
import { useLang } from "../../../i18n/useLang";
import type { Hazard } from "../safety";

const TEXT = {
  mr: {
    banned: "वापरू नका. भारतात बंदी असलेले कीटकनाशक:",
    restricted: "सावधान. वापरावर निर्बंध असलेले कीटकनाशक:",
    mono: "36% SL प्रकार बंद केला आहे आणि भाजीपाल्यावर बंदी आहे.",
    carbo: "फक्त 3% CG दाणेदार प्रकाराला परवानगी आहे.",
    crop: "या पिकावर बंदी आहे.",
    ask: "हे जुने उत्तर आहे. कृषी अधिकाऱ्यांना विचारा किंवा किसान कॉल सेंटरला फोन करा:",
  },
  hi: {
    banned: "इस्तेमाल न करें। भारत में प्रतिबंधित कीटनाशक:",
    restricted: "सावधान। सीमित उपयोग वाला कीटनाशक:",
    mono: "36% SL रूप बंद है और सब्जियों पर प्रतिबंध है।",
    carbo: "केवल 3% CG दानेदार रूप की अनुमति है।",
    crop: "इस फसल पर प्रतिबंध है।",
    ask: "यह पुराना उत्तर है। कृषि अधिकारी से पूछें या किसान कॉल सेंटर को फोन करें:",
  },
  en: {
    banned: "Do not use. Pesticide banned in India:",
    restricted: "Caution. Restricted pesticide:",
    mono: "The 36% SL form is withdrawn, and it is banned on vegetables.",
    carbo: "Only the 3% CG granule form is allowed.",
    crop: "Banned on this crop.",
    ask: "This is an old answer. Ask your agriculture officer or call the Kisan Call Centre:",
  },
};

const note = (name: string) => (name === "Monocrotophos" ? "mono" : name === "Carbofuran" ? "carbo" : "crop");

export function HazardNote({ found }: { found: Hazard[] }) {
  const { lang } = useLang();
  const t = TEXT[lang];
  if (found.length === 0) return null;
  const banned = found.filter((h) => h.level === "banned");
  const restricted = found.filter((h) => h.level === "restricted");

  return (
    <div
      role="alert"
      lang={lang}
      className={`border-t border-[var(--border)] px-4 py-3 sm:px-5 space-y-1.5 text-sm text-[var(--text)] ${
        banned.length ? "bg-[var(--danger-bg)]" : "bg-[var(--caution-bg)]"
      }`}
    >
      {banned.length > 0 && (
        <p className="text-base font-bold text-[var(--danger)]">
          {t.banned} <span lang="en">{banned.map((h) => h.name).join(", ")}</span>
        </p>
      )}
      {restricted.map((h) => (
        <p key={h.name}>
          <strong>
            {t.restricted} <span lang="en">{h.name}</span>.
          </strong>{" "}
          {t[note(h.name)]}
        </p>
      ))}
      <p>
        {t.ask}{" "}
        <a href="tel:18001801551" className="font-bold underline underline-offset-4 whitespace-nowrap">
          1800-180-1551
        </a>
      </p>
    </div>
  );
}
