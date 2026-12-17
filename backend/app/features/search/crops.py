"""Plain keyword rule, no model: when a question names a crop, answers about other crops are left out."""

import re

_B = r"(?<![ऀ-ॿ])"  # start of a Devanagari word
_E = r"(?![ऀ-ॿ])"   # end of a Devanagari word

# (words a farmer may type, start of the crop names used in the data)
_CROPS = [
    (rf"cotton|{_B}(?:कापूस|कापस|कपास)", ("cotton",)),
    (rf"soy[a]? ?bean|{_B}सोयाबीन", ("soybean", "soyabean")),
    (rf"onion|{_B}(?:कांदा|कांद्य|प्याज)", ("onion",)),
    (rf"tomato|{_B}(?:टोमॅटो|टोमाटो|टमाटर)", ("tomato",)),
    (rf"chill?i|{_B}(?:मिरच|मिर्च)", ("chilli",)),
    (rf"sugar ?cane|{_B}(?:ऊस{_E}|ऊसा|उसा|गन्ना|गन्ने)", ("sugarcane",)),
    (rf"chick ?pea|bengal ?gram|{_B}(?:हरभ|चना{_E}|चने{_E})", ("bengal gram", "bengalgram")),
    (rf"pigeon ?pea|red ?gram|\btur\b|arhar|{_B}(?:तूर|तुरी|अरहर)", ("pigeon pea",)),
    (rf"wheat|{_B}(?:गहू|गव्हा|गेहू)", ("wheat",)),
    (rf"maize|\bcorn\b|{_B}(?:मका{_E}|मक्या|मक्का|मक्के)", ("maize",)),
    (rf"mango|{_B}(?:आंबा|आंब्या|आम{_E})", ("mango",)),
    (rf"ground ?nut|peanut|{_B}(?:भुईमू|भुईमु|मूंगफली)", ("groundnut",)),
    (rf"brinjal|eggplant|{_B}(?:वांग|बैंगन)", ("brinjal",)),
    (rf"turmeric|{_B}(?:हळद|हल्दी)", ("turmeric",)),
    (rf"sorghum|jowar|{_B}(?:ज्वार|ज्वारी)", ("sorghum", "fodder sorghum")),
    (rf"\bokra\b|bhindi|{_B}(?:भेंडी|भिंडी)", ("bhindi", "okra")),
    (rf"pomegranate|{_B}(?:डाळिंब|अनार)", ("pomegranate",)),
    (rf"green ?gram|moong|{_B}(?:मूग|मूंग{_E})", ("green gram", "mung bean")),
    (rf"black ?gram|urad|{_B}(?:उडीद|उड़द)", ("black gram", "urd bean")),
    (rf"paddy|\brice\b|{_B}(?:भात{_E}|धान{_E})", ("paddy", "rice")),
    (rf"banana|{_B}केळ", ("banana",)),
    (rf"orange|{_B}(?:संत्र|संतर)", ("orange", "citrus")),
    (rf"mosambi|sweet lime|{_B}मोसंब", ("mosambi", "citrus")),
    (rf"papaya|{_B}(?:पपई|पपीता)", ("papaya",)),
    (rf"water ?melon|{_B}(?:कलिंगड|टरबूज|तरबूज)", ("watermelon",)),
    (rf"sesame|gingelly|{_B}(?:तीळ{_E}|तिल{_E}|तिळा)", ("sesame",)),
    (rf"cucumber|{_B}(?:काकडी|खीरा|खीरे)", ("cucumber",)),
    (rf"coriander|{_B}(?:कोथिंबी|कोथंबी|धनिया|धनिये)", ("coriander",)),
    (rf"bajra|pearl millet|{_B}बाजर", ("pearl millet", "bajra")),
    # आले also means "came", so only forms that can only be ginger
    (rf"\bginger\b|{_B}(?:अद्रक|अदरक|आले ?(?:पिक|पीक|लागवड)|आल्यावरील|आल्यातील|आल्यामधील)", ("ginger",)),
    (rf"\blemon\b|acid lime|{_B}(?:लिंबू|लिंबु|नींबू|निंबू)", ("lemon", "acid lime", "citrus")),
    (rf"cabbage|{_B}(?:कोबी|पानकोबी|पत्ता ?गोभी|बंद ?गोभी)", ("cabbage",)),
    (rf"cauliflower|{_B}(?:फुल ?कोबी|फूल ?गोभी)", ("cauliflower",)),
    (rf"cluster ?bean|\bguar\b|{_B}(?:गवार|ग्वार)", ("cluster bean", "guar")),
    (rf"french ?bean|rajma|{_B}(?:राजमा|घेवड)", ("french bean", "rajma", "beans")),
    (rf"marigold|{_B}(?:झेंडू|झेंडु|गेंदा|गेंदे)", ("marigold",)),
    (rf"bitter ?gourd|{_B}(?:कारल|कारले|करेल)", ("bitter gourd", "bittergourd")),
    (rf"drum ?stick|moringa|{_B}(?:शेवग|सहजन)", ("drum stick", "moringa")),
    (rf"coconut|{_B}(?:नारळ|नारियल)", ("coconut",)),
    # पेरून means "after sowing", so guava needs the whole word or its endings
    (rf"guava|{_B}(?:पेरू{_E}|पेरूच|पेरूव|पेरूत|पेरू बाग|अमरूद|अमरुद)", ("guava",)),
    (rf"potato|{_B}(?:बटाट|आलू{_E})", ("potato",)),
    (rf"custard ?apple|{_B}(?:सीताफळ|सीताफल|शरीफा)", ("custard apple",)),
    (rf"ridge ?gourd|{_B}(?:दोडक|तोरई|तुरई)", ("ridge gourd", "ribbed gourd")),
    (rf"bottle ?gourd|{_B}(?:दुधी|लौकी)", ("bottle gourd",)),
    (rf"pumpkin|{_B}(?:भोपळ|कद्दू)", ("pumpkin",)),
    (rf"garlic|{_B}(?:लसूण|लसण|लहसुन)", ("garlic",)),
    (rf"cow ?pea|{_B}(?:चवळी|लोबिया)", ("cowpea",)),
    (rf"fenugreek|{_B}मेथी", ("fenugreek", "methi")),
    (rf"capsicum|bell pepper|{_B}(?:ढोबळी|शिमला)", ("capsicum", "bell pepper")),
    (rf"musk ?melon|{_B}(?:खरबूज|खरबुज)", ("musk melon", "muskmelon", "melon")),
    (rf"sun ?flower|{_B}(?:सूर्यफूल|सूर्यफुल|सूरजमुखी)", ("sunflower",)),
    (rf"safflower|{_B}करडई", ("safflower",)),
    (rf"grape|{_B}(?:द्राक्ष|अंगूर)", ("grape",)),
    # गुलाबी बोंड अळी is pink bollworm, not rose
    (rf"\broses?\b|{_B}(?:गुलाब{_E}|गुलाबाच|गुलाबाव|गुलाबाला|गुलाबात)", ("rose",)),
    (rf"sapota|chiku|{_B}(?:चिकू|चीकू)", ("sapota",)),
    (rf"chrysanthemum|{_B}(?:शेवंती|गुलदाउदी)", ("chrysanthemum",)),
    (rf"\bfig\b|{_B}अंजीर", ("fig",)),
    (rf"jamun|{_B}(?:जांभूळ|जांभळ|जामुन)", ("jamun",)),
    (rf"spinach|{_B}(?:पालक{_E}|पालकाव)", ("spinach",)),
    # गाजर गवत is a weed (parthenium), not carrot
    (rf"carrot|{_B}गाजर(?! ?(?:गवत|घास))", ("carrot",)),
    (rf"mustard|{_B}(?:मोहरी|सरसों|सरसो)", ("mustard", "raya", "indian rapeseed")),
]
# Marathi and Hindi crop names typed in English letters, and common misspellings.
_ROMAN = [
    (r"\bkap(?:us|as|sa\w*|shi)\b", ("cotton",)),
    (r"\bsoy(?:a ?)?b[ie]a?n\b", ("soybean", "soyabean")),
    (r"\b(?:kand[ay]\w*|pyaa?j|pyaa?z|onian|onoin)\b", ("onion",)),
    (r"\b(?:tamatar|tamato|tomoto)\b", ("tomato",)),
    (r"\bmirch\w*", ("chilli",)),
    (r"\b(?:ganna|ganne|usala|usavar)\b", ("sugarcane",)),
    (r"\b(?:harbhar\w*|chana)\b", ("bengal gram", "bengalgram")),
    (r"\b(?:toor|turi?cha|turivar)\b", ("pigeon pea",)),
    (r"\b(?:gahu|gehu)\b", ("wheat",)),
    (r"\b(?:makka|makyav\w*)\b", ("maize",)),
    (r"\b(?:bhuimug|mungfali)\b", ("groundnut",)),
    (r"\b(?:haldi|halad)\b", ("turmeric",)),
    (r"\b(?:vangi|baingan)\b", ("brinjal",)),
]
_PATTERNS = [(re.compile(words, re.IGNORECASE), names) for words, names in _CROPS + _ROMAN]


def named_crops(query: str) -> tuple[str, ...]:
    """Data crop name prefixes for every crop the question names. Empty if none."""
    return tuple(name for pattern, names in _PATTERNS if pattern.search(query) for name in names)


def crop_word(query: str) -> str | None:
    """The word in the question that named the first crop found, as the farmer typed it."""
    for pattern, _ in _PATTERNS:
        found = pattern.search(query)
        if found:
            start = query.rfind(" ", 0, found.start()) + 1
            end = query.find(" ", found.end())
            return query[start: end if end >= 0 else len(query)]
    return None
