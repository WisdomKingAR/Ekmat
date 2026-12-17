# Assumptions

Not verified. Each says how to confirm it.

| Assumption | Confirm by |
|---|---|
| CSV column names in `app/corpus/fields.py` | `scripts/ingest.py --print-columns` on the real file |
| Season values are KHARIF, RABI, JAYAD or ZAID; year is four digits | Ingest drop counts |
| Largest batch and longest text the event API accepts (16 texts per batch used) | Event docs, speed probe |
| The reply's `cost` field may count against a credit limit | Ask at the help desk |
| Vector size fits memory on the chosen host | `--probe`, then check the host |
| Rate limit reply carries `details.retryAfterSeconds` and `Retry-After` | Tell Tejas |
| Client IP is the first `X-Forwarded-For` entry when `TRUST_PROXY=true` (can be spoofed) | Test on the deployed copy |
| Render settings in `render.yaml` (Python version, plan) | First deploy |
| `needs_question` asks on the first unfixed attribute (crop, season, query type) that differs | Product choice |
| `needs_question` counts as answered in evaluation | Product choice |
| A lone row merged from repeated calls counts as agreement | Hand check of groups |
| Stale means last year 2020 or earlier | Product choice |

## Known weak points
- An answer given only once is shown with a count of one, so there is little agreement to report.
- Label candidates come from plain top 10 search, which can favour the baseline.
- Baseline ignores the profile, so product versus baseline includes the profile effect.
- Refusal is measured on 14 test questions only.
- Evaluation sweep runtime on a large index is not measured.
- The deployed index is committed in `backend/deploy/index`.
