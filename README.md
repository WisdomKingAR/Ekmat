# Ekmat (एकमत)

**Live demo: https://ekmat-lyart.vercel.app**

<img src="docs/screenshot.jpg" alt="Ekmat chat on a phone: a question about fungus on soybean and the stored answer with chemical, amount and method" width="300">

A farmer asks a crop question in Marathi, Hindi or English, in a chat. Ekmat finds the closest past Kisan Call
Centre answer and shows it unchanged, with its year, district and how many answers agree. When
nothing is close enough, or the question is not about a crop problem, it says so.

It never writes text. Every answer on screen is a stored advisor answer.

All code is in [`backend/`](backend/) (API, data scripts, tests) and [`frontend/`](frontend/) (web app). Together they
are the source folder of this repo. Test queries and results are in [`evaluation/`](evaluation/README.md).

## The problem and who it is for

A farmer in Maharashtra with a pest on the crop today has call centre answers from years of earlier
calls that nobody can search in their own words. Ekmat is for that farmer, and for the people who
help them. Example: "कांद्यावरील थ्रिप्स साठी काय फवारावे" returns the advisor's stored answer for
thrips on onion, with the dose set in bold.

## How it works

1. Param 2 Embedding turns the question into a vector.
2. It is compared with 50,000 stored questions. Plain rules keep it to the named crop, group answers
   that agree, keep the same kind of problem (a disease question gets no insect spray), keep different doses apart and refuse prices, schemes, loans and insurance.
3. The stored answer is shown first, with up to three others behind a button.
4. Price and scheme questions get no answer, only fixed text with links to official government sites.

**Chat and follow ups** ([/chat](https://ekmat-lyart.vercel.app/chat)): a short follow up such as "how much?" borrows the earlier
question, and a new short problem such as "weed control" borrows only its crop. Plain rules join the
two texts and Param 2 embeds the result. Replies are stored answers or fixed sentences written by the
team. Follow ups are not part of the measured results.

**Pesticide warnings.** Some old answers name pesticides that India now bans or restricts. The card
names the chemical as the advisor wrote it, marks that word in the answer, and for a ban says "do not
use" in Marathi, Hindi and English at once. Where use is banned (everywhere, on that crop, or in that
formulation) the dose is not pulled out and the answer cannot be shared. Status comes from the CIB&RC
list of banned and restricted pesticides updated 31 October 2026 (ppqs.gov.in). By name matching,
about 300 of the 50,000 stored answers mention a banned one. Matching can miss spellings, so no
warning does not mean safe.

**When the question is thin.** A question that names no crop is not answered straight away: the app
asks which crop, with buttons for the ten crops asked about most, or the farmer types another. A
typed crop name joins the earlier question. This is a fixed rule, no model. If the farmer's own
question names a banned or restricted pesticide, the warning shows whatever answer was found.

**Known weak spots** from our own stress questions: "without chemicals" is not understood, a question
about two pests may get an answer for one, a long description of symptoms can match the wrong disease,
and Marathi typed in English letters is often not matched.

**Spraying safety.** Cards about a pesticide carry short precautions from the Plant Protection
Directorate's safe use page (ppqs.gov.in) and the 24 hour Poisons Information Centre number at AIIMS,
1800 116 117.

**Reading help.** The chat's own words follow the language you type in. Each answer card shows the crop
and problem, tidies greetings and stray dates (the original is one tap away) and lists chemical names,
amounts and method found by plain pattern matching. For Hindi and English readers the Marathi text
then starts folded to two lines, never when there is a warning. These facts are not measured, can
miss things, and about half the answers have a chemical the matching can name, so read the answer.
All warning and label text is fixed and typed by the team. Nothing is translated or generated.

Languages tested: Marathi, Hindi, English. Stored answers are mostly Marathi and are not translated.

## System architecture

```mermaid
flowchart TB
    subgraph build["Built once, before anyone asks"]
        csv["Kisan Call Centre records<br/>Maharashtra, data.gov.in"] --> ingest["Filter, sample 50,000,<br/>mask phone numbers and emails"]
        ingest --> index[("Index<br/>NumPy vectors + SQLite rows")]
        csv --> counts["Count calls by<br/>district and month"]
    end

    subgraph browser["Farmer's browser: React app on Vercel"]
        ask["Question in Marathi,<br/>Hindi or English"]
        alert["District list<br/>(location stays on the phone)"]
        card["Stored answer, unchanged,<br/>with pesticide warnings"]
    end

    subgraph api["API: FastAPI on Render"]
        context["Join a short follow up<br/>with the earlier question"]
        search["Keep to the named crop and problem,<br/>find the nearest stored questions"]
        decide{"Price or scheme question,<br/>or nothing close enough?"}
        group["Group answers that agree,<br/>keep different doses apart"]
        which["Ask which crop<br/>or what it is about"]
        none["No answer,<br/>official links"]
    end

    model{{"Param 2 Embedding<br/>(event API), the only AI model"}}

    ask --> context --> search --> decide
    context <-->|"question to vector"| model
    ingest <-->|"texts to vectors"| model
    index --> search
    decide -->|yes| none
    decide -->|no| group
    group -->|vague| which
    group -->|clear| card
    which -->|"farmer picks"| ask
    counts --> alert
    alert -->|"tap a problem"| ask
```

Every rule outside the model box is plain code. No part of the system writes text.

## What to watch for near you

On the home page a farmer can allow location, or pick a district, and see which crop problems
farmers there usually called about in this month of past years. It is plain counting over the 536,752
raw call records (`backend/scripts/district_alerts.py`), no model. The nearest district is worked out
in the browser from a built in list of approximate district centres, and the location is never sent
anywhere. Tapping an item runs an ordinary search.

It is not a live outbreak warning. Only about one call in ten names both a crop and a problem in its
question text, so the counts are a part of all calls, and more calls does not prove more disease.
8 of the 36 districts have too few such calls in any month to show anything.

## Results

Test split, 18 farming questions. The first answer was for the right crop and problem in **16 of 18**
(Param 2 nearest match alone: 11 of 18, plain keyword search: 2 of 18). A right one was in the top three in **17 of 18**. All **14**
out of scope questions were refused. In 2 of the 16, Ekmat first asks one narrowing question.
The problem matching rule and a wider crop list were added after seeing wrong answers, so this figure is likely optimistic. The set is small and was not judged by a farming expert: read
[`evaluation/`](evaluation/README.md) before quoting these.

## Every model call

Model: **Param 2 Embedding** (event API). All calls go through `backend/app/core/embed_client.py`.

1. Offline index build: stored question texts, sent as documents.
2. Offline index build: stored answer texts, sent as documents.
3. Run time: the farmer's question, sent as a query with a retrieval instruction, once per search.
   A reply to a narrowing question is a new search, so it sends the question again. In a chat
   follow up the text sent is the earlier question (or its crop) joined with the new one.
4. Offline, once: the four example questions (`scripts/cache_examples.py`). Their saved vectors are
   reused at run time, so those buttons make no call.
5. Offline evaluation and labelling: test and tune questions (`scripts/evaluate.py`,
   `scripts/label_page.py`, `scripts/evaluation_folder.py`), with and without the instruction.
6. Speed check: a sample of stored texts (`scripts/embed_all.py --probe`).
7. Setup: a few hand made sentences to check the API format.

8. Offline, once: the questions behind the district list are embedded to check that each one finds an
   answer in all three languages (`scripts/district_alerts.py`).

Retries of a failed request repeat the same call. Nothing else calls any model: no LLM, other
embedding model, re-ranker, speech or translation service. Stored vector files are cached output of
Param 2. Keyword rules, the BM25 comparison and text formatting are ordinary code.

## Run it

Backend (Python 3.13, from `backend/`). Copy `.env.example` to `.env` and fill the URL and key.

```powershell
py -3.13 -m venv .venv
```
```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
```
```powershell
.venv\Scripts\python -m pytest -q
```
```powershell
$env:DATA_DIR="deploy/index"; .venv\Scripts\python -m uvicorn app.main:create_app --factory --port 8000
```

Frontend (Node 22, from `frontend/`), then open http://localhost:5173:

```powershell
npm install
```
```powershell
npm run dev
```

The API contract is in [`docs/API_CONTRACT.md`](docs/API_CONTRACT.md). The backend runs on Render
(`render.yaml`) and the frontend on Vercel. The free backend sleeps when idle, so the first search
after a quiet spell can be slow. Live search needs the event API key, which the organisers issue for
the event only. The example buttons use saved vectors.

To rebuild the index from the source files, run `scripts/ingest.py` then `scripts/embed_all.py`.

## Data and licence

"District wise and month wise queries of farmers in Kisan Call Centre (KCC)", Open Government Data
Platform India (data.gov.in), Government of India, released under the National Data Sharing and
Accessibility Policy (NDSAP).

Maharashtra: 2023, 2024, 2025 (to 29 July) and 2026 (to 20 March), 540,420 records (536,752 calls once repeated call IDs are removed). A sample of 50,000
rows is indexed. The first 30,000 were sampled, then 20,000 more were picked (`scripts/grow_index.py`)
so that the mix of years, crops and query types is closer to that of all the usable rows. Weather, price and scheme calls, incomplete calls, repeated call IDs, referral only
answers and very long answers were left out by keyword rules.

The source answers contain mobile numbers and personal email addresses. These are masked in the
shipped data (`backend/scripts/redact.py`), and one answer that was only a list of private people is
removed. Otherwise answers are unchanged. Run that script again after rebuilding the index.

## Limits

- Old advisor answers can be out of date or wrong. Check a dose before using it.
- Maharashtra only. The source has no season values, so there is no season filter.
- The crop rule knows about 60 crops, matched by name. Other crops and other spellings are not filtered.
- Romanised Hindi or Marathi is treated as English.

## Licence

The code is under the MIT licence ([LICENSE](LICENSE)). The data keeps its own terms, above.

## Credits

- Backend, data, evaluation and deployment: Aaryan Nandkishor Raorane.
- Frontend design: Tejas Sharad Kute.
- The farmer picture on the home page is AI generated artwork, not a real person. It is decoration;
  no image model runs in the product.
- Evaluation questions by Tejas Sharad Kute, translated and labelled by Aaryan Nandkishor Raorane, with AI help.
- The code was written with AI coding tools (Claude Code). No AI model other than Param 2 Embedding
  runs inside the product.
