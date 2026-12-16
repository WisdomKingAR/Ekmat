# Ekmat backend design

## Requirements
- Search by meaning across Marathi, Hindi, English; group agreeing answers; abstain when unsure.
- One model (Param 2 Embedding), no generated text, no stored personal data.
- Two people, 24 hours, one small server. Expected index 20,000 to 50,000 rows (not yet decided).

## Flow
```text
KCC CSV -> ingest -> ingested.jsonl -> embed job (resumable shards) -> rows.sqlite + *.npy + manifest
query -> validate -> embed -> profile filter -> exact top 30 -> group -> answered | needs_question | no_match
```

## Modules
| Module | Interface | Hides |
|---|---|---|
| core/embed_client | embed(texts, kind) | HTTP format, batching, reply checks |
| corpus/store | load, filter, top_k, vectors | SQLite, npy files, integrity hashes |
| features/search | search, rank | relaxing, grouping, narrowing, abstention |
| features/indexing | ingest, run_embed_job | cleaning, merging, resume |
| features/evaluation | evaluate script, GET /evaluation | tuning, metrics |

A new feature is a new folder under `features/` plus one line in `main.py`.

## Trade offs
| Choice | Why | Cost | Revisit when |
|---|---|---|---|
| Exact search over NumPy, no vector database | Small index, nothing to host, exact results | Time and memory grow linearly | Latency measured too high, or past a few hundred thousand rows |
| float16 on disk and in memory, scored as float32 chunks | Half the memory | Some speed | Server memory is plentiful |
| Grouping per query | No offline clustering to maintain | Repeated work per request | Traffic grows |
| Index loaded at start, in memory rate limit | Simple | One process | More than one server |

## Failure behaviour
Damaged or mismatched index: startup fails. Bad API reply: 502. No index: search returns 500,
other endpoints work. No thresholds: no_match.
