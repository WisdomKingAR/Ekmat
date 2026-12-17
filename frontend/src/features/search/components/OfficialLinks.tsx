// Fixed text and government links for questions Ekmat does not answer. Plain keyword rule, no model.
import { useLang } from "../../../i18n/useLang";

// Mirrors the price and scheme words in backend/app/features/search/scope.py. Change both together.
const PRICE =
  /\b(?:prices?|mandi|msp|minimum support|e-?nam|market (?:rate|price)|sell(?:ing)? (?:my|the|our))\b|बाजार ?भाव|मंडी|हमीभाव|भाव काय|[चक]ा भाव|किंमत|कीमत/i;
const SCHEME =
  /\b(?:insurance|insurer|schemes?|subsid(?:y|ies)|yojana|pm[- ]?kisan|pm[- ]?kusum|loans?|interest rate|credit card)\b|विमा|विम्य|बीमा|बीमे|(?<!नि)योजन|अनुदान|सब्सिडी|कर्ज|ऋण|लोन|क्रेडिट कार्ड|पी\.? ?एम\.? ?किसान|किसान सन्मान|किसान सम्मान/i;

const TEXT = {
  mr: { price: "बाजारभावासाठी अधिकृत संकेतस्थळ पहा:", scheme: "योजना, अनुदान, कर्ज आणि विम्यासाठी अधिकृत संकेतस्थळे पहा:" },
  hi: { price: "बाज़ार भाव के लिए सरकारी वेबसाइट देखें:", scheme: "योजना, सब्सिडी, कर्ज और बीमा के लिए सरकारी वेबसाइट देखें:" },
  en: { price: "For market prices, see the official site:", scheme: "For schemes, subsidies, loans and insurance, see the official sites:" },
};

const CALL = {
  mr: "किसान कॉल सेंटर (मोफत):",
  hi: "किसान कॉल सेंटर (मुफ्त):",
  en: "Kisan Call Centre (toll free):",
};

const LINKS = {
  price: [{ name: "Agmarknet", url: "https://agmarknet.gov.in/" }],
  scheme: [
    { name: "MahaDBT", url: "https://mahadbt.maharashtra.gov.in/" },
    { name: "myScheme", url: "https://www.myscheme.gov.in/" },
  ],
};

export function OfficialLinks({ query }: { query: string }) {
  const { lang } = useLang();
  const kinds = (["price", "scheme"] as const).filter((kind) => (kind === "price" ? PRICE : SCHEME).test(query));
  return (
    <div lang={lang} className="mt-2 space-y-2 text-sm text-[var(--text)]">
      <p>
        {CALL[lang]}{" "}
        <a href="tel:18001801551" className="inline-block py-1.5 font-bold underline underline-offset-4 whitespace-nowrap">
          1800-180-1551
        </a>
      </p>
      {kinds.map((kind) => (
        <div key={kind}>
          <p>{TEXT[lang][kind]}</p>
          <ul className="flex flex-wrap justify-[inherit] gap-x-4">
            {LINKS[kind].map((link) => (
              <li key={link.url}>
                <a
                  href={link.url}
                  target="_blank"
                  rel="noreferrer"
                  lang="en"
                  className="inline-block py-1.5 font-bold underline underline-offset-4"
                >
                  {link.name}
                </a>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
