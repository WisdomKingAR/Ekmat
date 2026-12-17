// Opens WhatsApp with the stored answer. Nothing is sent unless the farmer presses send there.
import { useLang } from "../../../i18n/useLang";

const TEXT = {
  mr: { button: "WhatsApp वर पाठवा", note: "कॉल सेंटरचे जुने उत्तर, सल्ला नाही.", caution: "सावधान, निर्बंध असलेले कीटकनाशक:" },
  hi: { button: "WhatsApp पर भेजें", note: "कॉल सेंटर का पुराना उत्तर, सलाह नहीं।", caution: "सावधान, सीमित उपयोग वाला कीटनाशक:" },
  en: { button: "Share on WhatsApp", note: "A past call centre answer, not advice.", caution: "Caution, restricted pesticide:" },
};

export function ShareButton({ answer, year, cautions }: { answer: string; year: number; cautions: string[] }) {
  const { lang } = useLang();
  const t = TEXT[lang];
  const message = [
    answer,
    cautions.length ? `${t.caution} ${cautions.join(", ")}` : "",
    `${t.note} (${year}) https://ekmat-lyart.vercel.app`,
  ]
    .filter(Boolean)
    .join("\n\n");

  return (
    <a
      href={`https://wa.me/?text=${encodeURIComponent(message)}`}
      target="_blank"
      rel="noreferrer"
      className="text-xs font-bold underline underline-offset-4 py-1 text-[var(--success)]"
    >
      {t.button}
    </a>
  );
}
