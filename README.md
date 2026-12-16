# Ekmat (एकमत)

The farmer search that knows when it doesn't know. A farmer asks in Marathi, Hindi or English.
Ekmat finds similar past Kisan Call Centre questions, groups the answers that agree, shows how many
and how recently, and says "no good match" when nothing is close.

It never writes text. Every answer on screen is a stored advisor answer, unchanged.

Built for the BharatGen Embeddathon 2026. The code was written with AI coding tools. No AI model
other than Param 2 Embedding runs inside the product.

## Every model call

Model: Param 2 Embedding (event API). All calls go through `backend/app/core/embed_client.py`.

1. Offline index build: question texts, sent as documents, in batches.
2. Offline index build: answer texts, sent as documents (skipped with `--no-answers`).
3. Run time: the farmer's query, sent as a query, once per search.
4. Offline evaluation: gold queries, with the query instruction and also without it (ablation).
5. Offline labelling: gold queries as queries (`evaluate.py --label-candidates`).
6. Speed check: a sample of question and answer texts (`embed_all.py --probe`).
7. Setup: a few hand made sample sentences, to check the API format on 16 Dec.

Retries of a failed batch repeat the same call.

Nothing else calls any model. No LLM, other embedding model, re-ranker, speech or translation
service. Phone keyboard dictation, if a farmer uses it, only gives our code text.

Stored vector files are cached output of Param 2, not a second model.

Plain code rules run alongside Param 2: text cleanup, profile filters, duplicate merging, a guard
that keeps answers with different written quantities apart, and the narrowing question rule.

## Current state

The event API is connected and was checked on 16 Dec (2048 values per text, list input, query
instruction honoured). The data file is not in yet, so there is no index. No accuracy or search
speed number has been measured.

## Run the backend

From `backend/`, on Windows PowerShell:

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
.venv\Scripts\python -m uvicorn app.main:create_app --factory --port 8000
```

API docs at http://localhost:8000/docs. Copy `.env.example` to `.env` for the key and URL.

## Build the index

```powershell
.venv\Scripts\python scripts\ingest.py path\to\kcc.csv
```
```powershell
.venv\Scripts\python scripts\embed_all.py --probe 200
```
```powershell
.venv\Scripts\python scripts\embed_all.py
```

Then fill `gold/gold_queries.csv` (see `gold/README.md`) and run:

```powershell
.venv\Scripts\python scripts\evaluate.py --label-candidates
```
```powershell
.venv\Scripts\python scripts\evaluate.py
```

The second command writes `data/thresholds.json` (tuned on the `tune` split) and
`data/evaluation.json` (measured on the `test` split). Without thresholds, search answers
`no_match` by design.

## API

`GET /api/v1/health`, `GET /api/v1/options`, `POST /api/v1/search`, `GET /api/v1/evaluation`.

## Data and licence

Kisan Call Centre records, Government of India. **The exact file, its URL and its licence are still
to be recorded here after download.**

## Limits

- Old advisor answers can be out of date or wrong. Ekmat shows the year and does not give advice.
- Maharashtra only.
- The gold set is small. Treat accuracy numbers as indicative.
- Language detection is a rough script and word rule. Romanised Hindi or Marathi is labelled English.
- Grouping can still merge answers that differ in words, including doses spelled out as words.
- An index built with `--no-answers` groups similar questions, not agreeing answers. The shipped
  index mode must be stated here once built.
- The rate limit is per process and held in memory.
- One farmer interview informed the design.
