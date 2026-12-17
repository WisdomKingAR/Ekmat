// Fixed notes, typed by the team, for two requests the search cannot honour by itself:
// a way without chemicals, and the amount of the medicine named in the earlier answer.
import { useLang } from "../../../i18n/useLang";

const NO_CHEMICALS =
  /without\s+(using\s+)?(any\s+)?chemicals?|chemical[\s-]free|non[\s-]chemical|\borganic\b|सेंद्रिय|जैविक|रासायनिक.{0,25}(न वापरता|शिवाय|नको)|(बिना|बगैर).{0,15}(रसायन|रासायनिक|केमिकल)|(रसायन|केमिकल).{0,10}(के बिना|के बगैर)/i;
const AMOUNT = /\bdose\b|how much|how many|प्रमाण|मात्रा|डोस|किती|कितन/i;

const TEXT = {
  noChemicals: {
    mr: "तुम्ही रसायनाशिवाय उपाय विचारला आहे. एकमत हे तपासू शकत नाही. खालील साठवलेल्या उत्तरात रासायनिक औषध असू शकते.",
    hi: "आपने बिना रसायन वाला उपाय पूछा है। एकमत यह जाँच नहीं सकता। नीचे के सहेजे हुए उत्तर में रासायनिक दवा हो सकती है।",
    en: "You asked for a way without chemicals. Ekmat cannot check that. The stored answer below may use a chemical.",
  },
  amount: {
    mr: "हा पुन्हा शोधलेला निकाल आहे. खालील प्रमाण आधीच्या उत्तरातील औषधापेक्षा वेगळ्या औषधाचे असू शकते. औषधाचे नाव तपासा.",
    hi: "यह दोबारा खोजा गया नतीजा है। नीचे की मात्रा पहले वाले उत्तर की दवा से अलग दवा की हो सकती है। दवा का नाम जाँचें।",
    en: "This was searched again. The amount below may be for a different medicine than the earlier answer. Check the name.",
  },
};

export function AnswerCaveat({ question, followUp = false }: { question: string; followUp?: boolean }) {
  const { lang } = useLang();
  const notes = [
    NO_CHEMICALS.test(question) ? TEXT.noChemicals[lang] : null,
    followUp && AMOUNT.test(question) ? TEXT.amount[lang] : null,
  ].filter(Boolean);
  if (notes.length === 0) return null;
  return (
    <div role="note" lang={lang} className="space-y-1 rounded-lg border-2 border-[var(--accent)] bg-[var(--card)] p-3 text-sm font-bold text-[var(--text)]">
      {notes.map((note) => (
        <p key={note}>{note}</p>
      ))}
    </div>
  );
}
