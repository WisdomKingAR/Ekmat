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

The event API is connected and checked (query instruction honoured). Vectors are stored cut to 1024
values. No accuracy number has been measured yet.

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
.venv\Scripts\python scripts\ingest.py data\kcc_mh_2023.csv data\kcc_mh_2024.csv data\kcc_mh_2025.csv data\kcc_mh_2026_q1.csv --limit 30000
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

Source: "District wise and month wise queries of farmers in Kisan Call Centre (KCC)", Open Government
Data Platform India (data.gov.in), released under the National Data Sharing and Accessibility Policy
(NDSAP). Government of India.

Maharashtra files: 2023, 2024, 2025 (to 29 July) and 2026 (to 20 March), 540,420 calls. A sample of
30,000 rows is indexed. Left out: weather, market price and scheme calls, incomplete calls, repeated
call IDs, referral only answers and very long answers. The rules are keyword lists in
`backend/app/features/indexing/quality.py`, so some rows will be wrongly kept or dropped.

## Limits

- Old advisor answers can be out of date or wrong. Ekmat shows the year and does not give advice.
- Maharashtra only. The source has no season values, so there is no season filter.
- The gold set is small. Treat accuracy numbers as indicative.
- Language detection is a rough script and word rule. Romanised Hindi or Marathi is labelled English.
- Grouping can still merge answers that differ in words, including doses spelled out as words.
- An index built with `--no-answers` groups similar questions, not agreeing answers. The shipped
  index mode must be stated here once built.
- The rate limit is per process and held in memory.
- One farmer interview informed the design.
