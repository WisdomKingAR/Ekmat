# Ekmat API contract

Base path `/api/v1`. JSON, camelCase. No auth. Unknown request fields are rejected.

Success: `{ "success": true, "message": "OK", "data": ... }`
Error: `{ "success": false, "error": { "code", "message", "details" } }`

| Code | HTTP | Notes |
|---|---|---|
| VALIDATION_ERROR | 400 | `details.fields` |
| NOT_FOUND | 404 | |
| RATE_LIMITED | 429 | `details.retryAfterSeconds` and `Retry-After` header. 20 per minute per IP |
| UPSTREAM_FAILED | 502 | embedding API failed: offer retry |
| SERVER_ERROR | 500 | |

The client gives up after 15 seconds.

## GET /health
`data: { status: "ok", indexLoaded: boolean, thresholds: "evaluation" | "manual" | "untuned" }`

## GET /options
```text
data: { districts: [{id, name}], crops: [{id, nameEn}], seasons: string[], queryTypes: [{id, nameEn}] }
```
`seasons` is empty: the data has none, so show no season picker. Send `id` values back, never names.

## POST /search
```json
{ "query": "2 to 500 characters", "previousQuery": null, "uiLang": "mr",
  "profile": { "districtId": null, "cropId": null, "season": null },
  "narrowing": [ { "attribute": "cropId", "value": "ONION" } ] }
```
`previousQuery`: optional, the chat's earlier question. A short query naming no crop borrows from it;
the reply then has `contextQuery` set to it.
`uiLang`: mr, hi, en. `narrowing`: at most 3; attribute is cropId, season or queryType.

```text
data: {
  queryId: string,
  status: "answered" | "needs_question" | "no_match",
  confidence: { level: "high" | "medium" | "low", score: number },
  profileApplied: { districtId, cropId, season }   // each string | null
  profileRelaxed: boolean,
  stats: { candidates: number, latencyMs: number },
  groups: [ { groupId, rank, size, share, yearFirst, yearLast, stale: boolean, districts: string[],
              representative: { id, queryText, answerText, queryLang, answerLang, state, district,
                                crop, queryType, season: string | null, year } } ],
  question: null | { attribute, options: [ { value, labelEn, count } ] }
}
```
- `groups` is empty for `no_match`. `needs_question` still carries groups.
- `size` is how many stored answers agree. Show the count, never a percentage. Most are 1.
- `answerText` is shown exactly as sent. Never edit, translate or cut it silently.
- `crop` and `queryType` can be empty strings.
- `no_match` covers weak matches and out of scope questions (prices, schemes, loans, insurance, land records).

## GET /evaluation
```text
data: {
  generatedAt: string | null,
  sets: [ { id, name, size, byLang: [ { lang, n, baselineTop1, productTop1, baselineTop3, productTop3 } ] } ],
  curve: [ { threshold, coverage, accuracyWhenAnswered } ],
  ablations: [ { name, metric, a, b } ],
  failures: [ { query, lang, reason, shown } ],
  scale: { rowsIndexed, totalRowsAvailable, vectorDim, indexSizeMb, searchP50Ms, searchP95Ms, estHoursToEmbedAll }
}
```
Accuracy and share values are fractions from 0 to 1. Any number can be `null`: show "not measured yet".
