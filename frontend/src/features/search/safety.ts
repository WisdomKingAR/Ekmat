// Warns when a stored answer names a pesticide that India bans or restricts. Plain word matching.
// Source: CIB&RC, "List of pesticides which are banned, refused registration and restricted in use",
// updated 31.10.2026 (ppqs.gov.in). Spellings and trade names are the ones seen in the stored answers.

export interface Hazard {
  name: string;
  level: "banned" | "restricted";
}

const HI = "\\u0900-\\u097F";
/** A Devanagari word that starts here, so a short brand name is not found inside another word. */
const word = (stem: string) => `(?<![${HI}])(?:${stem})`;

const BANNED: [string, string][] = [
  ["Phorate", "phorate|\\bthimet|फोरेट|थिमेट|थायमेट"],
  ["Triazophos", "triazoph?os|ट्रायझो?फ|ट्रायझोफॉस|ट्राइजोफ"],
  ["Dichlorvos (DDVP)", "dichlor[ou]?vos|\\bddvp\\b|\\bnuvan|नुवान|न्युवान|डायक्लोरो?व्ह|डायक्लोरवो?स|डीडीव्हीपी|डीडीवीपी"],
  ["Carbaryl", `carbaryl|\\bsevin\\b|कार्बा[रऱ][ीि]ल|${word("सेव्हीन")}`],
  ["Phosphamidon", "phosphamidon|फॉस्फा?मिडॉन"],
  ["Parathion", "parathion|पॅराथि|पैराथि"],
  ["Paraquat", "paraquat|gramoxone|पॅराक्व|पैराक्व|ग्रामो[क्झस]+ोन"],
  ["Dicofol", "dicofol|डायकोफ[ोॉ]ल|डाइकोफ[ोॉ]ल"],
  ["Endosulfan", "endosulfan|[अए]न्?डोसल्फान|एंडोसल्फान"],
  ["Methomyl", `methomyl|\\blannate\\b|मिथोमिल|${word("लॅनेट|लेनेट")}`],
  ["Benomyl", "benomyl|बेनोमिल"],
  ["Diazinon", "diazinon|डायझिनॉन"],
  ["Fenthion", "fenthion|फेन्थिऑन"],
  ["Tridemorph", "tridemorph|calixin|ट्रायडेमॉर्फ|कॅलिक्सीन"],
  ["Dinocap", "dinocap|karathane|डायनोकॅप|कॅराथेन"],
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
    /sorghum|pea\b|peas|soybean|soyabean|castor|sunflower|bhindi|okra|brinjal|cauliflower|radish|turnip|tomato|apple|mango|grape/i,
  ],
  ["Oxyfluorfen", "oxyfluorfen|ऑक्सिफ्लोरफेन", /potato|groundnut/i],
  [
    "Dimethoate",
    `dimethoate|डायमिथोएट|${word("रोगर")}(?![${HI}])`,
    /tomato|cucumber|carrot|radish|onion|mango|banana|grape|guava|apple|papaya|melon|spinach|leafy|pomegranate|citrus|orange|sapota|strawberry/i,
  ],
];

const compile = (source: string) => new RegExp(source, "i");
const BANNED_RX = BANNED.map(([name, source]) => [name, compile(source)] as const);
const RESTRICTED_RX = RESTRICTED.map(([name, source, crops]) => [name, compile(source), crops] as const);

export function hazards(text: string, crop: string): Hazard[] {
  const found: Hazard[] = [];
  for (const [name, rx] of BANNED_RX) if (rx.test(text)) found.push({ name, level: "banned" });
  for (const [name, rx, crops] of RESTRICTED_RX) {
    if (rx.test(text) && (!crops || crops.test(crop))) found.push({ name, level: "restricted" });
  }
  return found;
}
