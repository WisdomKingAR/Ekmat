# How to fill gold_queries.csv

Correct rows are picked by a person. Say so wherever AI helped with anything else.
The set has 64 queries across Marathi, Hindi and English.

## Columns

| Column | What to put |
|---|---|
| `id` | A short name, different on every line: `q01`, `q02` |
| `lang` | `mr`, `hi` or `en` |
| `query` | What a farmer would ask. 2 to 500 characters. Use quotes if it has a comma |
| `correct_ids` | Row ids that truly answer it, separated by `;` |
| `district_id` | Optional. Like `PUNE` (same ids as `/options`) |
| `crop_id` | Optional. Like `SOYBEAN` |
| `season` | Optional. `KHARIF`, `RABI` or `JAYAD` |
| `split` | `tune` or `test` |

`tune` queries are used to choose the thresholds. `test` queries are used for the numbers we show.
Do not put the same question in both. Keep roughly half in each, with all three languages in each.
Once you have seen test results, do not edit the test lines to make the numbers look better.

## Steps

Run these from the `backend` folder, after the index is built.

1. Write the queries. Leave `correct_ids` empty.
2. Run `python scripts/evaluate.py --label-candidates`.
3. Open `data/label_candidates.csv`. For each query read the 10 rows.
4. Copy the ids of **every** row that answers correctly into `correct_ids`. Mark them all, not only the best.
5. Run `python scripts/evaluate.py`.

If you save from Excel, choose "CSV UTF-8" so Marathi and Hindi stay readable.

A query with empty `correct_ids` is left out of all numbers.

## What the numbers mean and do not mean

* The candidate list comes from plain nearest search. A correct row outside those 10 counts as
  wrong unless you add its id yourself, so the labels can favour the plain baseline.
* The product is counted correct only when the row shown on a group card is in `correct_ids`.
* The set is small. One query can move a percentage a lot, so always show `n` with it.
* Refusal is measured on the `NONE` rows only, which are a narrow kind of out of scope question.
* Search time (p50 and p95) covers ranking on this computer only. It leaves out the call to the
  embedding API and the network.
* The baseline searches all rows and ignores the profile.

## How thresholds are chosen

Only `tune` queries are used. Values tried come from the scores actually seen.
A setting must answer at least half the tune queries. Among those, the highest accuracy wins,
then the one that answers more.

## This set

Questions were collected by the team (two files in `source/`). Marathi and Hindi wordings are
translations made with AI help (`build_gold.py`). Answers are labelled by hand on the page made by
`scripts/label_page.py`, by a team member without farming training, who judged whether an answer
is for the same crop and the same problem, not whether the advice is agronomically right.

`correct_ids` can also be `NONE` (the product should refuse) or `MISSING` (a farming question that no
shown candidate answers; it counts as a miss).

Limits: the English questions are tidy and close to how the records are written. The keyword scope
rule was written after its author had seen the refusal questions, so the refusal score is optimistic.
