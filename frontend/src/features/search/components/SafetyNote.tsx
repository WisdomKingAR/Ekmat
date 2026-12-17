// Spraying precautions, typed by the team from the official pages: PPQS "Instruction for safe use of
// pesticide" (ppqs.gov.in) and the National Poisons Information Centre, AIIMS (aiims.edu).
import { useLang } from "../../../i18n/useLang";

const TEXT = {
  mr: {
    title: "फवारणी करताना काळजी घ्या",
    steps: [
      "हातमोजे, मास्क, टोपी आणि अंग झाकणारे कपडे वापरा.",
      "औषध हाताळताना खाऊ, पिऊ किंवा धूम्रपान करू नका.",
      "वाऱ्याच्या विरुद्ध दिशेने किंवा जोराच्या वाऱ्यात फवारू नका.",
      "वापरण्यापूर्वी डब्यावरील लेबल वाचा.",
      "फवारणीनंतर लगेच जनावरे किंवा माणसांना शेतात जाऊ देऊ नका.",
    ],
    poison: "विषबाधेची लक्षणे दिसली तर डॉक्टरांकडे जा आणि रिकामा डबा दाखवा. विष माहिती केंद्र, २४ तास:",
  },
  hi: {
    title: "छिड़काव करते समय सावधानी रखें",
    steps: [
      "दस्ताने, मास्क, टोपी और पूरा शरीर ढकने वाले कपड़े पहनें।",
      "दवा संभालते समय खाना, पीना या धूम्रपान न करें।",
      "हवा के विरुद्ध दिशा में या तेज़ हवा में छिड़काव न करें।",
      "उपयोग से पहले डिब्बे का लेबल पढ़ें।",
      "छिड़काव के तुरंत बाद पशुओं या लोगों को खेत में न जाने दें।",
    ],
    poison: "ज़हर के लक्षण दिखें तो डॉक्टर के पास जाएँ और खाली डिब्बा दिखाएँ। ज़हर सूचना केंद्र, 24 घंटे:",
  },
  en: {
    title: "Stay safe while spraying",
    steps: [
      "Wear gloves, a mask, a cap and clothes that cover the body.",
      "Do not eat, drink or smoke while handling the chemical.",
      "Do not spray against the wind or in strong wind.",
      "Read the label on the pack before use.",
      "Keep people and animals out of the field right after spraying.",
    ],
    poison: "If there are signs of poisoning, see a doctor and show the empty pack. Poisons helpline, 24 hours:",
  },
};

export function SafetyNote() {
  const { lang } = useLang();
  const t = TEXT[lang];
  return (
    <section lang={lang} className="border-t border-[var(--border)] px-4 py-3 sm:px-5 text-sm text-[var(--text)]">
      <details>
        <summary className="cursor-pointer font-bold py-1">{t.title}</summary>
        <ul className="list-disc pl-5 space-y-1 py-1">
          {t.steps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ul>
      </details>
      <p className="mt-1">
        {t.poison}{" "}
        <a href="tel:1800116117" className="font-bold underline underline-offset-4 whitespace-nowrap">
          1800 116 117
        </a>
      </p>
    </section>
  );
}
