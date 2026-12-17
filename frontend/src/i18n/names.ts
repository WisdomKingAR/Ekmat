// Fixed, hand written display names. Ids sent to the API are unchanged; unknown names stay as they are.
type Lang = "mr" | "hi" | "en";
type Pair = [mr: string, hi: string];

const NAMES: Record<string, Pair> = {
  // districts
  AHMADNAGAR: ["अहमदनगर", "अहमदनगर"], AKOLA: ["अकोला", "अकोला"], AMRAVATI: ["अमरावती", "अमरावती"],
  AURANGABAD: ["औरंगाबाद", "औरंगाबाद"], BEED: ["बीड", "बीड"], BHANDARA: ["भंडारा", "भंडारा"],
  BULDANA: ["बुलढाणा", "बुलढाणा"], CHANDRAPUR: ["चंद्रपूर", "चंद्रपुर"], DHULE: ["धुळे", "धुले"],
  GADCHIROLI: ["गडचिरोली", "गढ़चिरौली"], GONDIYA: ["गोंदिया", "गोंदिया"], HINGOLI: ["हिंगोली", "हिंगोली"],
  JALGAON: ["जळगाव", "जलगांव"], JALNA: ["जालना", "जालना"], KOLHAPUR: ["कोल्हापूर", "कोल्हापुर"],
  LATUR: ["लातूर", "लातूर"], MUMBAI: ["मुंबई", "मुंबई"], NAGPUR: ["नागपूर", "नागपुर"],
  NANDED: ["नांदेड", "नांदेड़"], NANDURBAR: ["नंदुरबार", "नंदुरबार"], NASIK: ["नाशिक", "नासिक"],
  OSMANABAD: ["उस्मानाबाद", "उस्मानाबाद"], PALGHAR: ["पालघर", "पालघर"], PARBHANI: ["परभणी", "परभणी"],
  PUNE: ["पुणे", "पुणे"], RAIGARH: ["रायगड", "रायगढ़"], RATNAGIRI: ["रत्नागिरी", "रत्नागिरी"],
  SANGLI: ["सांगली", "सांगली"], SATARA: ["सातारा", "सातारा"], SINDHUDURG: ["सिंधुदुर्ग", "सिंधुदुर्ग"],
  SOLAPUR: ["सोलापूर", "सोलापुर"], THANE: ["ठाणे", "ठाणे"], WARDHA: ["वर्धा", "वर्धा"],
  WASHIM: ["वाशिम", "वाशिम"], YEVATMAL: ["यवतमाळ", "यवतमाल"],
  // crops
  "Cotton (Kapas)": ["कापूस", "कपास"], Cotton: ["कापूस", "कपास"], "Soybean (bhat)": ["सोयाबीन", "सोयाबीन"],
  Onion: ["कांदा", "प्याज"], "Sugarcane (Noble Cane)": ["ऊस", "गन्ना"], Sugarcane: ["ऊस", "गन्ना"],
  "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)": ["हरभरा", "चना"], "Bengalgram/Chickpea": ["हरभरा", "चना"],
  "Pigeon pea (red gram/arhar/tur)": ["तूर", "अरहर"], Wheat: ["गहू", "गेहूं"], "Maize (Makka)": ["मका", "मक्का"],
  Maize: ["मका", "मक्का"], Chillies: ["मिरची", "मिर्च"], Tomato: ["टोमॅटो", "टमाटर"], Mango: ["आंबा", "आम"],
  "Groundnut (pea nut/mung phalli)": ["भुईमूग", "मूंगफली"], Brinjal: ["वांगी", "बैंगन"], Turmeric: ["हळद", "हल्दी"],
  "Sorghum (Jowar/Great Millet)": ["ज्वारी", "ज्वार"], "Bhindi(Okra/Ladysfinger)": ["भेंडी", "भिंडी"],
  Pomegranate: ["डाळिंब", "अनार"], "Black Gram (urd bean)": ["उडीद", "उड़द"],
  "Green Gram (Moong Bean/ Moong)": ["मूग", "मूंग"], "Paddy (Dhan)": ["भात", "धान"],
  "Sesame (Gingelly/Til)/Sesamum": ["तीळ", "तिल"], Watermelon: ["कलिंगड", "तरबूज"], Banana: ["केळी", "केला"],
  Orange: ["संत्रा", "संतरा"], Cucumber: ["काकडी", "खीरा"], Papaya: ["पपई", "पपीता"], Mosambi: ["मोसंबी", "मौसंबी"],
  Coriander: ["कोथिंबीर", "धनिया"], Ginger: ["आले", "अदरक"], Lemon: ["लिंबू", "नींबू"], Cabbage: ["कोबी", "पत्ता गोभी"],
  "Pearl Millet (Bajra/Bulrush Millet/Spiked Millet)": ["बाजरी", "बाजरा"], Potato: ["बटाटा", "आलू"],
  Guava: ["पेरू", "अमरूद"], "Custard Apple": ["सीताफळ", "सीताफल"], Marigold: ["झेंडू", "गेंदा"],
  // question types
  "Agriculture Mechanization": ["शेती यंत्रे", "कृषि यंत्र"], "Plant Protection": ["कीड आणि रोग", "कीट और रोग"], "Fertilizer Use and Availability": ["खत वापर", "खाद का उपयोग"],
  "Nutrient Management": ["अन्नद्रव्य (पोषण)", "पोषक तत्व"], "Weed Management": ["तण नियंत्रण", "खरपतवार"],
  "Cultural Practices": ["लागवड पद्धत", "खेती का तरीका"], Varieties: ["वाण (जाती)", "किस्में"],
  "Disease (Protozoan)": ["रोग", "रोग"], "Seeds and Planting Material": ["बियाणे", "बीज"], Seeds: ["बियाणे", "बीज"],
  "Nutrient Deficiency/Excessiveness Management": ["अन्नद्रव्य कमतरता", "पोषक तत्व की कमी"],
  "Sowing Time and Weather": ["पेरणीची वेळ", "बुवाई का समय"], "Water Management": ["पाणी व्यवस्थापन", "सिंचाई"],
  "Insect Management": ["कीड नियंत्रण", "कीट नियंत्रण"], "Pathogenic Disease Management": ["रोग नियंत्रण", "रोग नियंत्रण"],
};

export function displayName(name: string, lang: Lang): string {
  const pair = NAMES[name];
  if (!pair || lang === "en") return name;
  return pair[lang === "mr" ? 0 : 1];
}

export const UI = {
  mr: { askedFor: "हे उत्तर या प्रश्नासाठी दिले होते", facts: "मुख्य माहिती", chemicals: "औषध / खत", amounts: "प्रमाण", npk: "NPK आकडे हे खताच्या पाकिटावरील प्रकार आहेत, प्रमाण नाही (नत्र:स्फुरद:पालाश).", named: "या उत्तरात सांगितले आहे", how: "कसे वापरावे", advisor: "सल्लागाराचे उत्तर", check: "उत्तरातून आपोआप काढलेले. वापरण्यापूर्वी पूर्ण उत्तर वाचा.", original: "मूळ उत्तर पहा", tidy: "स्वच्छ उत्तर पहा", inMarathi: "सल्लागाराचे उत्तर:", chat: "चॅट", hello: "नमस्कार! तुमच्या पिकाबद्दल प्रश्न विचारा. मी कॉल सेंटरने पूर्वी दिलेली उत्तरे दाखवतो.", thanks: "आपले स्वागत आहे. आणखी काही विचारायचे असल्यास लिहा.", about: "संदर्भ", fresh: "नवीन चॅट", best: "सर्वात जवळचे उत्तर", more: (n: number) => `आणखी ${n} उत्तरे पहा`, less: "इतर उत्तरे लपवा", filter: "जिल्हा किंवा पीक निवडा" },
  hi: { askedFor: "यह उत्तर इस सवाल के लिए दिया गया था", facts: "मुख्य जानकारी", chemicals: "दवा / खाद", amounts: "मात्रा", npk: "NPK के अंक खाद के पैकेट पर लिखा प्रकार हैं, मात्रा नहीं (नाइट्रोजन:फॉस्फोरस:पोटाश)।", named: "इस उत्तर में बताया गया", how: "कैसे डालें", advisor: "सलाहकार का उत्तर", check: "उत्तर से अपने आप निकाला गया। उपयोग से पहले पूरा उत्तर पढ़ें।", original: "मूल उत्तर देखें", tidy: "साफ़ उत्तर देखें", inMarathi: "सलाहकार का उत्तर (मराठी में, जैसा दिया गया):", chat: "चैट", hello: "नमस्ते! अपनी फसल के बारे में सवाल पूछें। मैं कॉल सेंटर के पहले दिए गए उत्तर दिखाता हूँ।", thanks: "आपका स्वागत है। और कुछ पूछना हो तो लिखें।", about: "संदर्भ", fresh: "नई चैट", best: "सबसे मिलता जुलता उत्तर", more: (n: number) => `${n} और उत्तर देखें`, less: "बाकी उत्तर छिपाएं", filter: "जिला या फसल चुनें" },
  en: { askedFor: "This answer was given for the question", facts: "Key facts", chemicals: "Chemical / fertiliser", amounts: "Amounts", npk: "NPK numbers are the fertiliser type printed on the pack, not an amount (nitrogen:phosphorus:potash).", named: "What this answer names", how: "How", advisor: "The advisor's answer, as given", check: "Read out of the answer automatically. Read the full answer before use.", original: "Show original", tidy: "Show tidied", inMarathi: "The advisor's answer (in Marathi, as given):", chat: "Chat", hello: "Hello! Ask about your crop. I show answers the call centre gave before.", thanks: "You are welcome. Ask anything else about your crop.", about: "About", fresh: "New chat", best: "Closest answer", more: (n: number) => `See ${n} more`, less: "Hide other answers", filter: "Choose district or crop" },
} as const;
