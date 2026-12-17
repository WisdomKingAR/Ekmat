// The pest or disease named in the stored question, as a short label. Plain word matching.
type Lang = "mr" | "hi" | "en";

const PROBLEMS: [RegExp, Record<Lang, string>][] = [
  [/thrip|थ्रिप्स|फुलकिड/i, { mr: "थ्रिप्स", hi: "थ्रिप्स", en: "thrips" }],
  [/aphid|मावा|माहू/i, { mr: "मावा", hi: "माहू", en: "aphids" }],
  [/white ?fl|पांढरी माशी|सफेद मक्खी/i, { mr: "पांढरी माशी", hi: "सफेद मक्खी", en: "whitefly" }],
  [/jassid|leaf ?hopper|तुडतुड|फुदका/i, { mr: "तुडतुडे", hi: "फुदका", en: "jassids" }],
  [/boll ?worm|बोंड ?अळी|सुंडी/i, { mr: "बोंड अळी", hi: "सुंडी", en: "bollworm" }],
  [/fruit ?fl|फळमाशी|फल मक्खी/i, { mr: "फळमाशी", hi: "फल मक्खी", en: "fruit fly" }],
  [/white ?grub|हुमणी/i, { mr: "हुमणी", hi: "सफेद लट", en: "white grub" }],
  [/army ?worm|लष्करी अळी/i, { mr: "लष्करी अळी", hi: "आर्मी वर्म", en: "armyworm" }],
  [/borer|खोड ?(?:अळी|कीड)|पोखरणार|तना छेदक|फल छेदक/i, { mr: "पोखरणारी अळी", hi: "छेदक कीट", en: "borer" }],
  [/wilt|मर रोग|उकठा/i, { mr: "मर रोग", hi: "उकठा", en: "wilt" }],
  [/blight|करपा|झुलसा/i, { mr: "करपा", hi: "झुलसा", en: "blight" }],
  [/mildew|भुरी/i, { mr: "भुरी", hi: "भुरी रोग", en: "mildew" }],
  [/red ?rot|लाल ?(?:सड|कूज)/i, { mr: "लाल कूज", hi: "लाल सड़न", en: "red rot" }],
  [/leaf ?spot|पानावरील ठिपके|पत्ती धब्बा/i, { mr: "पानावरील ठिपके", hi: "पत्ती धब्बा", en: "leaf spot" }],
  [/weed|herbicide|(?<![\u0900-\u097F])तण|खरपतवार/i, { mr: "तण", hi: "खरपतवार", en: "weeds" }],
  [/sucking|रस ?शोषक|रस चूसक/i, { mr: "रस शोषक कीड", hi: "रस चूसक कीट", en: "sucking pests" }],
];

export function problemIn(question: string, lang: Lang): string {
  return PROBLEMS.filter(([rx]) => rx.test(question)).slice(0, 3).map(([, label]) => label[lang]).join(", ");
}
