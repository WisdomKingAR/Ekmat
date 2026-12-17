# Evaluation

| File | What it holds |
|---|---|
| `queries.csv` | 64 questions, the answers marked correct, and the tune or test split |
| `outputs.csv` | The 32 test questions, what Ekmat returned, and what plain keyword search returned |
| `results.json` | The measured numbers, as shown on the Evaluation page |
| `crop_check.csv` | 20 questions on the crop rule, with the answer before and after it was widened |

Thresholds were chosen on the `tune` half only. Numbers are from the `test` half: 18 farming
questions (6 each in Marathi, Hindi, English) and 14 questions Ekmat should refuse.

| Language | n | Param 2 nearest only, first answer | Ekmat, first answer | Param 2 nearest, top 3 | Ekmat, top 3 |
|---|---|---|---|---|---|
| Marathi | 6 | 2 | 5 | 2 | 5 |
| Hindi | 6 | 4 | 5 | 5 | 6 |
| English | 6 | 5 | 6 | 5 | 6 |
| **All** | **18** | **11** | **16** | **12** | **17** |

Out of scope questions refused: **14 of 14** with the keyword rule, **5 of 14** without it.

## Against keyword search

The same 18 questions, plain BM25 over the stored question and answer text.

| First answer right | Marathi | Hindi | English | All 18 | Right one in top 3 |
|---|---|---|---|---|---|
| Keyword search (BM25) | 1 | 0 | 1 | **2** | 5 |
| Ekmat | 5 | 5 | 6 | **16** | 17 |

This is a simple keyword search, with exact words and no stemming, spelling or script handling. A
stronger one would do better. The stored text is mostly Marathi answers and English questions, which
is one reason Hindi questions find nothing by words.

## Crop rule check

The rule that keeps an answer on the asked crop first knew about 25 crops. A test miss (ginger leaves
answered with a cucumber answer) showed the gap, and it was widened to about 60. Because that miss was
a test question, the step from 15 to 16 of 18 is **not** a clean measurement.

As a separate check, 20 new questions were written, mostly on crops the old rule did not know, and run
before and after. Counted by the crop recorded on the returned answer: the asked crop (or, for one
question, a general answer) came back for 6 of 20 before and 19 of 20 after. The twentieth is now
refused. This counts the crop only, not whether the advice is right. One lemon record is labelled
lemon in the source data but its text speaks of chilli. These 20 lean towards the gap being fixed, so
they are not a measure of overall accuracy.

## Read these numbers with care

- 2 of Ekmat's 16 correct first answers appear only after a narrowing question is answered or skipped.
- The problem matching rule was added after seeing wrong answers. Grouping was required to stay on
  during tuning.
- The index was grown from 30,000 to 50,000 rows. On these test questions the first answer went from
  16 to 15 of 18 and top 3 from 16 to 17. We kept the larger index because over all 36 farming
  questions, tune half included, it did better (33 against 30 first answers). The tune half set the
  thresholds, so that comparison is not independent evidence.
- The set is small. One question moves a language by 17 points.
- "Correct" means same crop and same problem. The labeller has no farming training, so this does
  not show that the advice is agronomically right.
- Only answers found by Param 2 were put on the labelling page (two rounds, one for each index size).
  A good answer outside that list counts as wrong.
- The keyword answers were judged in a separate, last round, by a labeller who knew they came from
  keyword search. It was not a blind comparison.
- The crop rule and the refusal rule were written after their author had seen questions like the
  ones tested, so their gains are likely optimistic.
- The English questions are tidy and close to how the records are written. Marathi and Hindi
  wordings are AI assisted translations.
