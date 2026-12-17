"""Builds gold_queries.csv from the team's question files. Run once, before labelling.

Marathi and Hindi wordings are translations made with AI help. Correct them here or on the tick page.
"""

import csv
from pathlib import Path

HERE = Path(__file__).parent

# question number in farmer_questions_50.csv -> wording used (None keeps the English)
CROP = {
    "en": {1: None, 10: None, 16: None, 22: None, 26: None, 33: None, 37: None, 3: None, 13: None, 25: None,
           29: None, 45: None},
    "mr": {
        2: "सोयाबीनवर खोड अळीसाठी काय फवारावे?",
        11: "कापसाला खताची मात्रा किती द्यावी?",
        17: "तुरीच्या शेतातील तण कसे नियंत्रित करावे?",
        23: "उसातील हुमणी अळीचे नियंत्रण कसे करावे?",
        27: "मक्यासाठी खताची शिफारस काय आहे?",
        34: "कांद्यातील तण कसे काढावे?",
        4: "सोयाबीनला एकरी किती खत द्यावे?",
        12: "कापसातील तण नियंत्रणासाठी कोणती पद्धत चांगली आहे?",
        18: "तुरीचे चांगले उत्पादन देणारे वाण कोणते?",
        35: "वांग्यावरील फळ पोखरणाऱ्या अळीचे नियंत्रण कसे करावे?",
        39: "हळदीवरील पानावरील ठिपके रोगासाठी काय करावे?",
        44: "हरभऱ्यावरील भुरी रोग कसा नियंत्रित करावा?",
    },
    "hi": {
        6: "महाराष्ट्र के लिए सोयाबीन की कौन सी किस्में अच्छी हैं?",
        14: "कपास की कौन सी किस्म लगानी चाहिए?",
        20: "अरहर में शाखाएँ और फूल बढ़ाने के लिए क्या छिड़कें?",
        24: "गन्ने में लाल सड़न रोग की रोकथाम कैसे करें?",
        30: "मिर्च में ड्रिप से कौन सा घुलनशील खाद दें?",
        36: "भिंडी में फुदका और सफेद मक्खी का नियंत्रण कैसे करें?",
        7: "बुवाई से पहले सोयाबीन के बीज का उपचार कैसे करें?",
        15: "कपास के खेत से अतिरिक्त पानी कैसे निकालें?",
        32: "टमाटर में फूल बढ़ाने के लिए क्या करें?",
        41: "अदरक के पत्ते पीले क्यों पड़ रहे हैं, कैसे रोकें?",
        42: "मूंगफली में उकठा रोग कैसे नियंत्रित करें?",
        47: "केले में ड्रिप से खाद देने का कार्यक्रम क्या है?",
    },
}
# questions from farmer_questions_new_50.csv that must get no answer
REFUSE_NUMBERS = range(1, 21)
REFUSE_EXTRA = [
    ("mr", "आज बाजारात कापसाचा भाव काय आहे?"),
    ("mr", "पीक विम्यासाठी अर्ज कसा करावा?"),
    ("mr", "शेततळ्यासाठी अनुदान किती मिळते?"),
    ("mr", "पीक कर्ज कसे मिळेल?"),
    ("hi", "प्याज का मंडी भाव क्या है?"),
    ("hi", "पीएम किसान की किस्त क्यों नहीं आई?"),
    ("hi", "ट्रैक्टर पर सब्सिडी कितनी मिलती है?"),
    ("hi", "किसान क्रेडिट कार्ड कैसे बनवाएँ?"),
]


def read(name: str) -> dict[int, str]:
    with (HERE / "source" / name).open(encoding="utf-8-sig", newline="") as handle:
        return {int(r["No"]): r["Question"] for r in csv.DictReader(handle)}


def main() -> None:
    crop, other = read("farmer_questions_50.csv"), read("farmer_questions_new_50.csv")
    rows = []
    for lang, picked in CROP.items():
        for i, (number, text) in enumerate(picked.items()):  # alternate, so halves are balanced
            rows.append([f"a{number:02d}", lang, text or crop[number], "", "", "", "", "tune" if i % 2 == 0 else "test"])
    for number in REFUSE_NUMBERS:
        rows.append([f"r{number:02d}", "en", other[number], "NONE", "", "", "", "tune" if number % 2 else "test"])
    for i, (lang, text) in enumerate(REFUSE_EXTRA):
        rows.append([f"x{i + 1:02d}", lang, text, "NONE", "", "", "", "tune" if i % 2 == 0 else "test"])
    with (HERE / "gold_queries.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "lang", "query", "correct_ids", "district_id", "crop_id", "season", "split"])
        writer.writerows(rows)
    print(f"{len(rows)} rows: {sum(r[3] != 'NONE' for r in rows)} to label, {sum(r[3] == 'NONE' for r in rows)} to refuse")


if __name__ == "__main__":
    main()
