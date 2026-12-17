# Evaluation

| File | What it holds |
|---|---|
| `queries.csv` | 64 questions, the answers marked correct, and the tune or test split |
| `outputs.csv` | The 32 test questions, what Ekmat returned, and what plain keyword search returned |
| `results.json` | The measured numbers, as shown on the Evaluation page |

Thresholds were chosen on the `tune` half only. Numbers are from the `test` half: 18 farming
questions (6 each in Marathi, Hindi, English) and 14 questions Ekmat should refuse.

| Language | n | Param 2 nearest only, first answer | Ekmat, first answer | Param 2 nearest, top 3 | Ekmat, top 3 |
|---|---|---|---|---|---|
| Marathi | 6 | 3 | 5 | 3 | 5 |
| Hindi | 6 | 4 | 5 | 5 | 5 |
| English | 6 | 5 | 6 | 6 | 6 |
| **All** | **18** | **12** | **16** | **14** | **16** |

Out of scope questions refused: **14 of 14** with the keyword rule, **5 of 14** without it.

## Read these numbers with care

- 1 of Ekmat's 16 correct first answers appears only after a narrowing question is answered or skipped.
- The problem matching rule was added after seeing wrong answers. It lifted the first answer from
  15 to 16 and lowered top 3 from 17 to 16. Grouping was required to stay on during tuning.
- The set is small. One question moves a language by 17 points.
- "Correct" means same crop and same problem. The labeller has no farming training, so this does
  not show that the advice is agronomically right.
- Only answers found by Param 2 were put on the labelling page. A good answer outside that list
  counts as wrong.
- Keyword search (BM25) is shown in `outputs.csv` but **not scored**, because its answers were never
  labelled. Scoring them as wrong would be unfair.
- The crop rule and the refusal rule were written after their author had seen questions like the
  ones tested, so their gains are likely optimistic.
- The English questions are tidy and close to how the records are written. Marathi and Hindi
  wordings are AI assisted translations.
