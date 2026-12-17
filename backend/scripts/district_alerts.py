"""What farmers in each district call about in each month, counted from all the raw KCC calls.

Plain counting, no model. Param 2 is used only to check that tapping an item would find an answer in
all three languages. Writes ../frontend/src/features/alerts/alerts.json. Run from the backend folder.

    python scripts/district_alerts.py --dry-run   # counts only, no API calls
    python scripts/district_alerts.py
"""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import Settings  # noqa: E402
from app.core.embed_client import Param2Client  # noqa: E402
from app.core.thresholds import load_thresholds  # noqa: E402
from app.corpus.store import Corpus  # noqa: E402
from app.features.search.problems import _KIND_RX, _NAMED_RX  # noqa: E402
from app.features.search.schemas import SearchRequest  # noqa: E402
from app.features.search.service import SearchService  # noqa: E402

OUT = BACKEND_DIR.parent / "frontend" / "src" / "features" / "alerts" / "alerts.json"
MIN_CALLS = 10  # fewer than this in a district and month says nothing
ITEMS = 4

# data crop name prefix -> key used by the frontend
CROPS = {
    "cotton": "cotton", "soybean": "soybean", "onion": "onion", "sugarcane": "sugarcane",
    "bengal gram": "chickpea", "bengalgram": "chickpea", "pigeon pea": "tur", "wheat": "wheat",
    "maize": "maize", "chilli": "chilli", "tomato": "tomato", "groundnut": "groundnut",
    "brinjal": "brinjal", "turmeric": "turmeric", "mango": "mango", "sorghum": "sorghum",
    "bhindi": "okra", "pomegranate": "pomegranate", "black gram": "urad", "green gram": "moong",
    "paddy": "paddy", "orange": "orange", "mosambi": "mosambi", "banana": "banana",
}

# How each problem is asked about. The words must be ones problems.py recognises.
PROBLEMS = {
    "thrips": ("थ्रिप्स", "थ्रिप्स", "thrips"),
    "aphid": ("मावा", "माहू", "aphids"),
    "whitefly": ("पांढरी माशी", "सफेद मक्खी", "whitefly"),
    "jassid": ("तुडतुडे", "फुदका", "jassids"),
    "bollworm": ("बोंड अळी", "सुंडी", "bollworm"),
    "borer": ("पोखरणारी अळी", "फल छेदक", "borer"),
    "fruitfly": ("फळमाशी", "फल मक्खी", "fruit fly"),
    "grub": ("हुमणी", "सफेद लट (हुमणी)", "white grub"),
    "armyworm": ("लष्करी अळी", "आर्मी वर्म (लष्करी अळी)", "armyworm"),
    "wilt": ("मर रोग", "उकठा", "wilt"),
    "blight": ("करपा", "झुलसा", "blight"),
    "mildew": ("भुरी", "भुरी रोग", "mildew"),
    "redrot": ("लाल कूज", "लाल सड़न", "red rot"),
    "leafspot": ("पानावरील ठिपके", "पत्ती धब्बा", "leaf spot"),
    "rust": ("तांबेरा", "गेरुआ", "rust"),
    "disease": ("रोग", "रोग", "disease"),
    "insect": ("कीड", "कीट", "insects"),
    "weed": ("तण", "खरपतवार", "weeds"),
}
CROP_WORDS = {
    "cotton": ("कापूस", "कपास", "cotton"), "soybean": ("सोयाबीन", "सोयाबीन", "soybean"),
    "onion": ("कांदा", "प्याज", "onion"), "sugarcane": ("ऊस", "गन्ना", "sugarcane"),
    "chickpea": ("हरभरा", "चना", "chickpea"), "tur": ("तूर", "अरहर", "pigeon pea"),
    "wheat": ("गहू", "गेहूं", "wheat"), "maize": ("मका", "मक्का", "maize"),
    "chilli": ("मिरची", "मिर्च", "chilli"), "tomato": ("टोमॅटो", "टमाटर", "tomato"),
    "groundnut": ("भुईमूग", "मूंगफली", "groundnut"), "brinjal": ("वांगी", "बैंगन", "brinjal"),
    "turmeric": ("हळद", "हल्दी", "turmeric"), "mango": ("आंबा", "आम", "mango"),
    "sorghum": ("ज्वारी", "ज्वार", "sorghum"), "okra": ("भेंडी", "भिंडी", "okra"),
    "pomegranate": ("डाळिंब", "अनार", "pomegranate"), "urad": ("उडीद", "उड़द", "black gram"),
    "moong": ("मूग", "मूंग", "green gram"), "paddy": ("भात", "धान", "paddy"),
    "orange": ("संत्रा", "संतरा", "orange"), "mosambi": ("मोसंबी", "मौसंबी", "mosambi"),
    "banana": ("केळी", "केला", "banana"),
}


def question(crop: str, problem: str, lang: int) -> str:
    """lang 0 Marathi, 1 Hindi, 2 English. The frontend builds the same sentence from the JSON words."""
    templates = ("{c} पिकावरील {p} नियंत्रण कसे करावे?", "{c} में {p} का नियंत्रण कैसे करें?", "How to control {p} in {c}?")
    return templates[lang].format(c=CROP_WORDS[crop][lang], p=PROBLEMS[problem][lang])


def problem_of(text: str) -> str | None:
    for name, rx in _NAMED_RX.items():
        if rx.search(text):
            return name
    kinds = [k for k, rx in _KIND_RX.items() if rx.search(text)]
    return kinds[0] if len(kinds) == 1 else None


def count() -> tuple[dict, Counter]:
    counts: dict[tuple[str, int], Counter] = defaultdict(Counter)
    seen, stats = set(), Counter()
    for path in sorted((BACKEND_DIR / "data").glob("kcc_mh_*.csv")):
        with path.open(encoding="utf-8-sig", errors="replace", newline="") as handle:
            for r in csv.DictReader(handle):
                if r["KCCCallID"] in seen:
                    continue
                seen.add(r["KCCCallID"])
                stats["calls"] += 1
                crop_name = r["Crop"].strip().lower()
                crop = next((key for prefix, key in CROPS.items() if crop_name.startswith(prefix)), None)
                problem = problem_of(r["QueryText"])
                district = r["DistrictName"].strip().upper().replace("MUMBAI SUBURBAN", "MUMBAI")
                if not (crop and problem and district.isalpha() and r["month"].strip().isdigit()):
                    continue
                stats["counted"] += 1
                counts[district, int(r["month"])][crop, problem] += 1
    return counts, stats


def answerable(pairs: list) -> set:
    """The pairs whose question finds an answer in Marathi, Hindi and English."""
    settings = Settings(upstream_timeout_s=60, data_dir=BACKEND_DIR / "deploy" / "index")
    corpus, api = Corpus.load(settings.data_dir), Param2Client(settings)
    service = SearchService(corpus, api, settings, load_thresholds(settings.data_dir))
    texts = [question(c, p, lang) for c, p in pairs for lang in range(3)]
    vectors = []
    for start in range(0, len(texts), 32):
        vectors += list(api.embed(texts[start:start + 32], "query"))
    found = [service.rank(v, SearchRequest(query=t)).status != "no_match" for t, v in zip(texts, vectors)]
    return {pair for i, pair in enumerate(pairs) if all(found[3 * i:3 * i + 3])}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    counts, stats = count()
    wanted = {k: [(pair, n) for pair, n in c.most_common(12) if n >= MIN_CALLS] for k, c in counts.items()}
    pairs = sorted({pair for items in wanted.values() for pair, _ in items})
    print(f"{stats['calls']} calls, {stats['counted']} name a crop and a problem, {len(pairs)} different pairs")
    good = set(pairs) if args.dry_run else answerable(pairs)
    print(f"{len(pairs) - len(good)} pairs left out because a language found no answer:", sorted(set(pairs) - good))

    districts: dict[str, dict[str, list]] = defaultdict(dict)
    for (district, month), items in sorted(wanted.items()):
        kept = [[crop, problem, n] for (crop, problem), n in items if (crop, problem) in good][:ITEMS]
        if kept:
            districts[district][str(month)] = kept
    print(f"{len(districts)} districts; Akola December: {districts.get('AKOLA', {}).get('12')}")
    if args.dry_run:
        return
    used = [item for months in districts.values() for items in months.values() for item in items]
    data = {"calls": stats["calls"], "crops": {c: CROP_WORDS[c] for c in sorted({i[0] for i in used})},
            "problems": {p: PROBLEMS[p] for p in sorted({i[1] for i in used})}, "districts": districts}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
