// Warns when a stored answer names a pesticide that India bans or restricts. Plain word matching.
// Source: CIB&RC, "List of pesticides which are banned, refused registration and restricted in use",
// updated 31.10.2026 (ppqs.gov.in). Spellings and trade names are the ones seen in the stored answers.

export interface Hazard {
  name: string;
  level: "banned" | "restricted";
  /** The word as the advisor wrote it, so the farmer can find it in the answer. */
  word: string;
}

const HI = "\\u0900-\\u097F";
/** A Devanagari word that starts here, so a short brand name is not found inside another word. */
const word = (stem: string) => `(?<![${HI}])(?:${stem})`;

const BANNED: [string, string][] = [
  ["Phorate", "phorate|\\bthimet|फोरेट|थिमेट|थायमेट"],
  ["Triazophos", "triazoph?os|ट्रायझो?फ|ट्रायझोफॉस|ट्राइजोफ"],
  ["Dichlorvos (DDVP)", "dichlor[ou]?vos|\\bddvp\\b|\\bnuvan|नुवान|न्युवान|डायक्लोरो?व|डीडीव्हीपी|डीडीवीपी"],
  ["Carbaryl", `carbaryl|\\bsevin\\b|कार्बा[रऱ][ीि]ल|${word("सेव्हीन")}`],
  ["Phosphamidon", "phosphamidon|फॉस्फा?मिडॉन"],
  ["Parathion", "parathion|पॅराथि|पैराथि"],
  ["Paraquat", "paraquat|gramoxone|पॅराक्व|पैराक्व|ग्रामो[क्झस]+ो[नम]"],
  ["Dicofol", "dicofol|डायकोफ[ोॉ]ल|डाइकोफ[ोॉ]ल"],
  ["Endosulfan", "endosulfan|[अए]न्?डोसल्फान|एंडोसल्फान"],
  ["Methomyl", `methomyl|\\blannate\\b|मिथोमिल|${word("लॅनेट|लेनेट")}`],
  ["Benomyl", "benomyl|बेनोमिल"],
  ["Diazinon", "diazinon|डायझिनॉन"],
  ["Fenthion", "fenthion|फेन्थिऑन"],
  ["Tridemorph", "tridemorph|calixin|ट्रायडेमॉर्फ|कॅलिक्सीन"],
  ["Dinocap", "dinocap|karathane|डायनोकॅप|कॅराथेन"],
  ["Lindane", "lindane|लिंडेन"],
  ["Aldicarb", "aldicarb|अल्डीकार्ब"],
  ["Aldrin", "\\baldrin\\b|अल्ड्रिन|अल्ड्रीन"],
  ["Trichlorfon", "trichlorfon|ट्रायक्लोरफॉन"],
  ["Thiometon", "thiometon|थायोमेटॉन"],
  ["Linuron", "linuron|लिन्युरॉन"],
  ["Alachlor", "alachlor|अ?[ॅऍ]लाक्लोर|ॲलाक्लोर"],
];

// `crops` limits a warning to the crops the list names; without it the warning is always shown.
const RESTRICTED: [string, string, RegExp?][] = [
  ["Monocrotophos", "monocrotophos|मोनो ?क्रो[टफ]"],
  ["Carbofuran", "carbofuran|furadan|कार्बोफ्य?ु|फ्युर[ॅा]?डॉ?ा?न"],
  ["Chlorpyrifos", "chlorpyri|क्लोरो?पा[यइ]रीफ", /\bber\b|citrus|lime|lemon|orange|mosambi|tobacco/i],
  ["Quinalphos", "quinalphos|क्[वी]+नॉ?लफॉ?स", /jute|cardamom|sorghum/i],
  ["Mancozeb", "mancozeb|मॅ?न्कोझेब", /guava|sorghum|tapioca/i],
  [
    "Malathion",
    "malathion|मॅलाथि",
    // "pea" must not catch pigeon pea, chickpea or cowpea, and "apple" not custard apple
    /sorghum|(?<!pigeon |chick |cow )\bpeas?\b|soybean|soyabean|castor|sunflower|bhindi|okra|brinjal|cauliflower|radish|turnip|tomato|(?<!custard )\bapple|mango|grape/i,
  ],
  ["Oxyfluorfen", "oxyfluorfen|ऑक्सिफ्लोरफेन", /potato|groundnut/i],
  // allowed only on wheat
  ["Trifluralin", "trifluralin|ट्रायफ्लु?्?[युऱर]*[ाॅ]?ली?िन|ट्रायफ्लुरॅलीन", /^(?!.*wheat)/i],
  ["Fenitrothion", "fenitrothion|sumithion|फेनी?ट्रोथिऑन|सुमिथिऑन"],
  ["DDT", "\\bddt\\b|डीडीटी|डी\\.डी\\.टी"],
  ["Captafol", "captafol|कॅप्टाफॉल"],
  [
    "Dimethoate",
    `dimethoate|डायमिथोएट|${word("रोगर")}(?![${HI}])`,
    /tomato|cucumber|carrot|radish|onion|mango|banana|grape|guava|apple|papaya|melon|spinach|leafy|pomegranate|citrus|orange|sapota|strawberry/i,
  ],
];

const compile = (source: string) => new RegExp(source, "i");
const BANNED_RX = BANNED.map(([name, source]) => [name, compile(source)] as const);
const RESTRICTED_RX = RESTRICTED.map(([name, source, crops]) => [name, compile(source), crops] as const);

const LETTER = /[\p{L}\p{M}]/u;

/** The whole word around the first match, or "" when there is none. */
function written(text: string, rx: RegExp): string {
  const found = rx.exec(text);
  if (!found) return "";
  let from = found.index;
  let to = from + found[0].length;
  while (from > 0 && LETTER.test(text[from - 1])) from--;
  while (to < text.length && LETTER.test(text[to])) to++;
  return text.slice(from, to);
}

/** True when the warning means the dose must not be pulled out in large type or shared. */
export function forbidsDose(found: Hazard[], text: string): boolean {
  return found.some(
    (h) =>
      h.level === "banned" ||
      !["Monocrotophos", "Carbofuran", "Captafol"].includes(h.name) || // banned on this crop or in farming
      (h.name === "Monocrotophos" && /36\s*(?:%|टक्के)?\s*(?:SL|एस\.?\s?एल)|३६\s*(?:%|टक्के)/i.test(text)),
  );
}

export function hazards(text: string, crop: string): Hazard[] {
  const found: Hazard[] = [];
  for (const [name, rx] of BANNED_RX) {
    const word = written(text, rx);
    if (word) found.push({ name, level: "banned", word });
  }
  for (const [name, rx, crops] of RESTRICTED_RX) {
    const word = !crops || crops.test(crop) ? written(text, rx) : "";
    if (word) found.push({ name, level: "restricted", word });
  }
  return found;
}
