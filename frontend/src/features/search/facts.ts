// Plain rules, no model. Display tidying and "key facts" read out of a stored answer.
export type Lang = "mr" | "hi" | "en";

const DIGIT = "[0-9०-९]";
const NUM = `${DIGIT}+(?:[.]${DIGIT}+)?(?:\\s*(?:ते|से|to)\\s*${DIGIT}+(?:[.]${DIGIT}+)?)?`;

// Fertiliser grades printed on packs. Advisors type them with spaces ("19 19 19"), which reads like stray numbers.
const ZERO = "(?:00|००|0|०)";
const GRADES = [
  "19 19 19", "12 61 00", "00 52 34", "13 00 45", "00 00 50", "10 26 26", "12 32 16", "18 46 00", "20 20 00",
].map((grade) => {
  const parts = grade.split(" ").map((n) =>
    n === "00" ? ZERO : `(?:${n}|${n.replace(/[0-9]/g, (d) => "०१२३४५६७८९"[Number(d)])})`,
  );
  const rx = new RegExp(`(?<![0-9०-९])(?:NPK[\\s:\\-]*)?${parts.join("[\\s:.\\-]+")}(?![0-9०-९])`, "gi");
  return { rx, label: `NPK ${grade.replace(/ /g, ":")}` };
});

// Some answers type the vowel as two characters (अ followed by ॅ or ॉ), which shows a dotted circle.
const joinVowels = (text: string) => text.replace(/\u0905\u0945/g, "\u0972").replace(/\u0905\u0949/g, "\u0911");

const labelGrades = (text: string) => GRADES.reduce((out, { rx, label }) => out.replace(rx, label), text);

/** Removes greetings, sign offs, date stamps and masked contacts. Advice words are not touched. */
export function tidy(text: string): string {
  return labelGrades(joinVowels(text))
    .split("\n")
    .map((line) =>
      line
        .replace(/[\t ]+/g, " ")
        .replace(/^\s*(?:नमस्कार|शेतकरी साहेब|शेतकरी बंधूंनो|शेतकरी बंधू|प्रिय शेतकरी|किसान भाई|Dear farmer)\s*(?:सर)?\s*[,!.:\-]*\s*/i, "")
        .replace(/(?:आपणास\s*)?(?:धन्यवाद|Thank you|Thanks)(?:\s*(?:सर|शुभ दिवस|शुभ दिन))?\s*[.!।]*/gi, "")
        .replace(new RegExp(`(?:दिनांक|दि\\.)?\\s*[-:]?\\s*${DIGIT}{1,2}\\s*/\\s*${DIGIT}{1,2}\\s*/\\s*(?:20|२०)${DIGIT}{2}`, "g"), "")
        .replace(/(?:मो\.?\s*नं\.?\s*[:\-]?\s*)?\[(?:क्रमांक|ईमेल) काढला\](?:\s*[\/,]\s*)?/g, "")
        .replace(/https?:\/\/\S+/g, "")
        .replace(/<\/?[a-z]+\.?>?/gi, "")
        .replace(/ {2,}/g, " ")
        .replace(/^\s*(?:⦁|•|-{1,}|={1,})\s*/, "")
        .trim(),
    )
    .filter((line) => /[\p{L}\p{N}]/u.test(line))
    .join("\n");
}

// Names as printed on packs, so a farmer can ask for them in a shop.
const NAMES: [RegExp, string][] = [
  [/emamectin|इमामे?क्टी?न/i, "Emamectin benzoate"],
  [/imidacloprid|इमिडाक्लोप्रि?ड/i, "Imidacloprid"],
  [/thiamethoxam|थायो?(?:मि|मे)थो?[क्झसॉ]*[ाोॉ]?म/i, "Thiamethoxam"],
  [/acephate|[अए]सि?फेट/i, "Acephate"],
  [/monocrotophos|मोनो ?क्रो(?:टो)?फ[ोाॉ]स/i, "Monocrotophos"],
  [/fipronil|फि?प्रो?निल/i, "Fipronil"],
  [/chlorantraniliprole|क्लोरो?[अॅ]*ँ?ट्र[ाॅ]*निलि?प्रोल/i, "Chlorantraniliprole"],
  [/cyhalothrin|सायहॅ?लो?थ्रीन|सायलोथ्री?न/i, "Lambda cyhalothrin"],
  [/profenofos|प्रोफेनोफॉस/i, "Profenofos"],
  [/cypermethrin|सायपरमेथ्रीन/i, "Cypermethrin"],
  [/chlorpyri|क्लोरो?पा[यइ]रीफॉ?ो?स/i, "Chlorpyrifos"],
  [/acetamiprid|[अए]सिटा?मा?प्रि?ड/i, "Acetamiprid"],
  [/flonicamid|फ्लोनी?कॅ?मी?ड/i, "Flonicamid"],
  [/diafenthiuron|डायफेन[\u0900-\u097F]{0,4}रोन/i, "Diafenthiuron"],
  [/carbendazim|कार्बे?न्डाझि?म|बावीस्ट[ीि]न/i, "Carbendazim"],
  [/mancozeb|मॅ?न्कोझेब/i, "Mancozeb"],
  [/hexaconazole|हेक्[झस]ाकोना[झजॅ]+ोल/i, "Hexaconazole"],
  [/propiconazole|प्रोपिकोनॅ?झोल/i, "Propiconazole"],
  [/copper oxychloride|कॉ?ो?पर ऑक्सि?क्लोराई?ड/i, "Copper oxychloride"],
  [/azoxystrobin|[अए]झॉ?ो?[क्झ]*ा?य?स्ट्रॉ?ो?बी?न/i, "Azoxystrobin"],
  [/chlorothalonil|क्लोरोथॅलॉ?नील/i, "Chlorothalonil"],
  [/metalaxyl|मेटॅ?लॅ?क्झील/i, "Metalaxyl"],
  [/thiophanate|थियोफिनेट/i, "Thiophanate methyl"],
  [/oxyfluorfen|[ऑओ]क्सी ?फ्ल[ूु][ऑओ]?रो?फेन/i, "Oxyfluorfen"],
  [/tebuconazole|टेब्[युू]+कोना?[ॅ]?झोल/i, "Tebuconazole"],
  [/dimethoate|डायमेथोएट/i, "Dimethoate"],
  [/spinosad|स्पिनोसॅ?ड/i, "Spinosad"],
  [/trichoderma|ट्रायकोडर्मा/i, "Trichoderma"],
  [/quizalofop|क्विझालो\s*फॉ?ो?[फप]/i, "Quizalofop ethyl"],
  [/imazethapyr|इमॅ?झेथा?पायर/i, "Imazethapyr"],
  [/pendimethalin|पेंडीमेथा?[लॅ]ीन/i, "Pendimethalin"],
  [/glyphosate|ग्लायफोसेट/i, "Glyphosate"],
  [/atrazine|अॅ?ट्राझीन/i, "Atrazine"],
  [/streptocycline|स्ट्रेप्टोसायक्लीन/i, "Streptocycline"],
  [/neem|azadirachtin|निंबोळी/i, "Neem extract"],
  [/humic|ह्यु?ूमि?िक/i, "Humic acid"],
  [/NPK 19:19:19/, "NPK 19:19:19"],
  [/NPK 12:61:00/, "NPK 12:61:00"],
  [/NPK 00:52:34/, "NPK 00:52:34"],
  [/NPK 13:00:45/, "NPK 13:00:45"],
  [/NPK 00:00:50/, "NPK 00:00:50"],
  [/NPK 10:26:26/, "NPK 10:26:26"],
  [/NPK 12:32:16/, "NPK 12:32:16"],
  [/NPK 18:46:00/, "NPK 18:46:00"],
  [/NPK 20:20:00/, "NPK 20:20:00"],
  [/\burea\b|युरिया|यूरिया/i, "Urea"],
  [/\bDAP\b|डीएपी|डी\.ए\.पी/i, "DAP"],
];

// Shop names advisors use, with what the pack holds. साफ also means "clean", so it needs a dose or
// its chemical beside it.
const BRANDS: [RegExp, string][] = [
  [/(?<![ऀ-ॿ])साफ(?=\s*[(\-]?\s*(?:[0-9०-९]|कार्बे|(?:हे\s+)?बुरशी))|(?<=(?:ग्रॅम|ग्राम)\s)साफ(?![ऀ-ॿ])|\bsaaf\b/i, "Carbendazim + Mancozeb"],
  [/कोराजन|कोरेजन|\bcoragen\b/i, "Chlorantraniliprole"],
  [/प्रोक्लेम|\bproclaim\b/i, "Emamectin benzoate"],
  [/अ[ॅ]?क्टारा|अ[ॅ]?क्टरा|एक्टारा|ऍक्टारा|\bactara\b/i, "Thiamethoxam"],
  [/अलीका|अलिका|\balika\b/i, "Thiamethoxam + Lambda cyhalothrin"],
  [/कॉन्फिडोर|कोन्फिडोर|कॉन्फीडर|\bconfidor\b/i, "Imidacloprid"],
  [/ब्ल[्यू]+ ?कॉपर|ब्लू कोपर|blue copper/i, "Copper oxychloride"],
  [/रिडोमिल|\bridomil\b/i, "Metalaxyl + Mancozeb"],
  [/(?<![A-Za-z])M[ -]?45(?![0-9])|एम[ -]?४५|एम[ -]?45/i, "Mancozeb"],
  [/(?<![ऀ-ॿ])रोगर(?![ऀ-ॿ])/, "Dimethoate"],
  [/परस्युट|\bpursuit\b/i, "Imazethapyr"],
  [/टरगा|\btarga\b/i, "Quizalofop ethyl"],
  [/सेन्कोर|सेंकोर|मेट्रीब्युझीन|metribuzin|\bsencor\b/i, "Metribuzin"],
  [/अलग्रिप|\balgrip\b|मेटसल्फ्युरॉन/i, "Metsulfuron methyl"],
  [/2 ?, ?4 ?-? ?(?:डी|D\b)|२ ?, ?४ ?-? ?डी/i, "2,4-D"],
  [/सल्फर|\bsulphur\b|\bsulfur\b|गंधक/i, "Sulphur"],
];

export interface Named {
  /** Name as printed on the pack. */
  name: string;
  /** The advisor's word when it is in Devanagari and differs, so it can be found in the answer. */
  word: string;
}

function chemicals(text: string): Named[] {
  const all: Named[] = [];
  for (const [rx, name] of [...BRANDS, ...NAMES]) {
    const found = rx.exec(text)?.[0].trim() ?? "";
    if (found && !all.some((n) => n.name === name)) all.push({ name, word: /[ऀ-ॿ]/.test(found) ? found : "" });
  }
  // "Mancozeb" adds nothing beside "Carbendazim + Mancozeb"
  return all.filter((n) => !all.some((other) => other !== n && other.name.split(" + ").includes(n.name)));
}

const UNITS: [RegExp, Record<Lang, string>][] = [
  [/^(?:ग्रॅम|ग्रॉम|ग्राम|gm|gram|g)$/i, { mr: "ग्रॅम", hi: "ग्राम", en: "g" }],
  [/^(?:मिली|मिलि|मि\.?लि\.?|ml)$/i, { mr: "मिली", hi: "मिली", en: "ml" }],
  [/^(?:किलो|kg)$/i, { mr: "किलो", hi: "किलो", en: "kg" }],
  [/^(?:लिटर|लीटर|litre|liter|lit)$/i, { mr: "लिटर", hi: "लीटर", en: "litre" }],
  [/^(?:एकर|acre)$/i, { mr: "एकर", hi: "एकड़", en: "acre" }],
  [/^(?:हेक्टर|हेक्टरी|hectare)$/i, { mr: "हेक्टर", hi: "हेक्टेयर", en: "hectare" }],
];
const UNIT = "(?:ग्रॅम|ग्रॉम|ग्राम|gram|gm|किलो|kg|मि\\.?लि\\.?|मिली|मिलि|ml|लिटर|लीटर|litre|liter|lit)";
const AREA = "(?:लिटर|लीटर|litre|liter|lit|एकर|acre|हेक्टरी|हेक्टर|hectare)";
const AMOUNT = new RegExp(`(${NUM})\\s*(${UNIT})(?:\\s*(?:/|प्रति|प्रती|per)\\s*(${NUM})?\\s*(${AREA}))?`, "gi");

const ascii = (s: string) => s.replace(/[०-९]/g, (d) => String("०१२३४५६७८९".indexOf(d)));
const unit = (raw: string, lang: Lang) => UNITS.find(([rx]) => rx.test(raw))?.[1][lang] ?? raw;

export function keyFacts(text: string, lang: Lang): { names: Named[]; amounts: string[] } {
  const names = chemicals(text);
  const amounts: string[] = [];
  for (const [, n, u, per, area] of text.matchAll(AMOUNT)) {
    if (!area && /^(?:लिटर|लीटर|lit|litre|liter)$/i.test(u)) continue; // water alone is not a dose
    const to = lang === "en" ? " to " : lang === "hi" ? " से " : " ते ";
    const num = (v: string) => ascii(v).replace(/\s*(?:ते|से|to)\s*/, to);
    const amount = `${num(n)} ${unit(u, lang)}${area ? ` / ${per ? `${num(per)} ` : ""}${unit(area, lang)}` : ""}`;
    if (!amounts.includes(amount)) amounts.push(amount);
  }
  return { names: names.slice(0, 4), amounts: amounts.slice(0, 4) };
}

// How to apply, only when the answer says it in words. A "do not" anywhere in the answer hides it.
const METHODS: [RegExp, Record<Lang, string>][] = [
  [/फवार|छिड़?काव|\bspray/i, { mr: "फवारणी", hi: "छिड़काव", en: "Spray on the crop" }],
  [/आळवणी|ड्रे[ंन]चिंग|\bdrench/i, { mr: "आळवणी", hi: "जड़ों में डालना (ड्रेंचिंग)", en: "Pour at the roots (drench)" }],
  [/बीज ?प्रक्रिया|बीज ?उपचार|seed treatment/i, { mr: "बीजप्रक्रिया", hi: "बीज उपचार", en: "Treat the seed" }],
];
const DO_NOT = /करू नये|करू नका|करु नये|न करें|नहीं करें|do not|don't/i;

export function methods(text: string, lang: Lang): string[] {
  return DO_NOT.test(text) ? [] : METHODS.filter(([rx]) => rx.test(text)).map(([, label]) => label[lang]);
}

/** Language of what was typed, so the reply's own words match it. */
export function typedLang(text: string, fallback: Lang): Lang {
  if (!/[ऀ-ॿ]/.test(text)) return /[a-z]{2}/i.test(text) ? "en" : fallback;
  const words = text.split(/[^ऀ-ॿ]+/);
  const mr = words.filter((w) => /^(?:आहे|आहेत|काय|कसे|कसा|कशी|करावे|करावी|करू|फवारू|देऊ|घेऊ|टाकू|मध्ये|साठी|किती|घ्यावे|द्यावे|कधी|कोणते|माझ्या)$/.test(w) || /ळ|वरील|ातील|ावर$|ावरील/.test(w)).length;
  const hi = words.filter((w) => /^(?:है|हैं|क्या|कैसे|में|करें|करे|का|की|के|लिए|नहीं|कौन|कब|कितना|कितनी|और|रहे|रहा|दें|डालें|मेरी|मेरे|पर)$/.test(w)).length;
  if (hi > mr) return "hi";
  if (mr > hi) return "mr";
  return fallback === "en" ? "mr" : fallback;
}
