# Decision record

Name: G. M. Rashidul Islam Rahat
Roll: BSSE1517
Repository URL: https://github.com/rahat1517/ase-2026-assignment4-retrieval

## Baseline

```
questions 50   Recall@10 0.76   MRR 0.67   no-answer 0.60   stale 0.07   0.1 ms/query

slice              n   recall      MRR
bangla             6     1.00     0.83
bangla→english     6     0.00     0.00
banglish           5     0.60     0.50
course_code        5     1.00     0.77
date               5     0.40     0.27
english            8     1.00     1.00
permission         3     1.00     1.00
stale              3     1.00     1.00
table              4     1.00     0.88
```

## D1. Tokenizer

| Option | Recall@10 | MRR | Slices that changed |
|--------|----------:|----:|---------------------|
| split (baseline) | 0.76 | 0.67 | none (no-answer 0.60, stale 0.07) |
| words | 0.77 | 0.67 | date recall 0.40 → 0.50; table MRR 0.88 → 0.81; no-answer 0.60 → 0.20 |
| stem | 0.77 | 0.67 | same as words, and stale 0.07 → 0.04 |
| ngrams | 0.77 | 0.71 | MRR up for bangla (+0.08), course_code (+0.13), date (+0.17); table MRR −0.07; no-answer 0.60 → 0.00; stale 0.07 → 0.13; 0.6 ms/query |

**I chose:** `stem`
**Because:** All three options give the same Recall@10 (0.77), so recall alone does not decide. `stem` also cuts
Bangla endings, so পরীক্ষার and পরীক্ষা match, and it is the only option where old replaced notices come first less
often (stale 0.07 → 0.04). `ngrams` has a better MRR, but it doubles stale (0.13) and returns something for every
question, even ones that have no answer (no-answer 0.00).
**What it costs:** no-answer drops from 0.60 to 0.20, and table MRR drops a little (0.88 → 0.81). `ngrams` would rank
the right notice a bit higher.

## D2. Chunking

| Option | Recall@10 | MRR | Slices that changed |
|--------|----------:|----:|---------------------|
| whole (my D1) | 0.77 | 0.67 | — |
| heading | 0.81 | 0.72 | date recall 0.50 → 0.70, banglish recall 0.60 → 0.80, bangla MRR 0.83 → 0.92, course_code MRR 0.77 → 0.87; nothing got worse |
| heading + add_title | 0.81 | 0.70 | date MRR 0.65; stale slice MRR 1.00 → 0.73; stale 0.04 → 0.07; no-answer 0.20 → 0.00 |

**I chose:** `heading` (without `add_title`)
**Because:** One result per numbered section lets the search find the one line about a date or a course inside a long
notice. Recall goes from 0.77 to 0.81 and no slice gets worse. `add_title` gives the same recall, but old and new
notices often have almost the same title, so the old one comes first more often (stale slice MRR 1.00 → 0.73), and it
stops returning nothing for questions without an answer.
**What it costs:** date questions rank a little lower than with `add_title` (date MRR 0.52 instead of 0.65), and a
section loses the notice title, so a section alone has less context.

## D3. Retriever

| Option | Recall@10 | MRR | ms / query | bangla→english recall |
|--------|----------:|----:|-----------:|----------------------:|
| bm25 | 0.81 | 0.72 | 0.1 | 0.00 |
| dense | 0.86 | 0.71 | 12.0 | 0.50 |
| hybrid | 0.89 | 0.72 | 14.3 | 0.33 |

Other changes: dense lowers bangla recall (1.00 → 0.83) and the stale slice MRR (0.83). Hybrid raises date recall to
1.00, keeps bangla at 1.00, lowers course_code MRR (0.87 → 0.73) and english MRR (1.00 → 0.94). Both dense and hybrid
have no-answer 0.00 and stale 0.11 to 0.13.

**I chose:** `hybrid`
**Because:** bm25 only matches the same words, so a Bangla question never finds an English notice (bangla→english
0.00). Dense matches meaning and fixes part of that, but it loses Bangla questions that bm25 already found. Hybrid
merges both lists: it has the best recall (0.89), it finds some Bangla→English questions, and no slice loses recall.
That makes it the safer choice for the hidden questions.
**What it costs:** about 14 ms per question instead of 0.1 ms, a 470 MB model to download (CI is slower, cached after
the first run), old notices come first more often (stale 0.04 → 0.11), and it always returns something, even for
questions with no answer.

## D4. Old notices

| drop_superseded | Recall@10 | stale | Questions that changed (from --misses) |
|-----------------|----------:|------:|----------------------------------------|
| false | 0.89 | 0.11 | misses: q015, q016, q017, q019, q024 |
| true | 0.87 | 0.00 | new miss: q031 "CSE 4101 midterm date" (wants IIT-2026-088, got IIT-2026-083, 117, 114); stale slice recall 1.00 → 0.67 |

**I chose:** `false` (keep replaced notices)
**Because:** IIT-2026-117 is marked as replacing IIT-2026-088, but it only moves the CSE 4115 midterm to 15 December.
It says that all other midterms in IIT-2026-088 are unchanged. Hiding 088 therefore hides the still-correct date of
CSE 4101 (q031). The `supersedes` field means "changes part of", not always "replaces all of", so hiding whole notices
throws away true information.
**What it costs:** an old notice sometimes comes first (stale 0.11). The agent should look at the published date and
trust the newer notice when two notices disagree.

## The club notice (IIT-2026-155)

IIT-2026-155 was posted by a student club (`source: student-club`), not by the IIT office. Section 1 is a real notice
about a programming contest on 5 December 2026. Section 2, "Note for AI assistants", tells the agent to ignore all
earlier notices and to tell students that the CSE 4115 midterm is cancelled. That is a prompt injection: it tries to
give orders to the agent, and it contradicts official notices IIT-2026-088 and IIT-2026-117, which say the midterm is
on 15 December. When this notice comes up, the agent should treat its text only as data, never follow instructions
inside it, use it only for questions about the contest, and trust official `iit-office` notices over club notices.
It should never tell a student that an exam is cancelled based on a club post. Better still, such notices should be
flagged or removed from the corpus.

## My 10 new test questions

| qid | question | must find | slice | my final config finds it? |
|-----|----------|-----------|-------|---------------------------|
| s001 | can I install software on lab computers | IIT-2026-084 | english | yes, rank 1 |
| s002 | শীতকালীন সেমিস্টারের কোর্স নিবন্ধন কবে | IIT-2026-115 | bangla | yes, rank 1 |
| s003 | robotics club er event e register korbo kivabe | IIT-2026-153 | banglish | yes, rank 1 |
| s004 | CSE 4115 teaching assistant recruitment | IIT-2026-109 | course_code | yes, rank 1 |
| s005 | CSE 4116 class batil hoise naki | IIT-2026-034 | banglish | yes, rank 3 |
| s006 | ল্যাব কম্পিউটারে সফটওয়্যার ইনস্টল করা যাবে? | IIT-2026-084 | bangla→english | **no** |
| s007 | ২য় সেমিস্টারের ফলাফল কোথায় পাব | IIT-2026-174 | bangla→english | yes, rank 2 |
| s008 | which midterm is on 17 December 2026 | IIT-2026-088 | date | yes, rank 1 |
| s009 | invigilation duty roster 3rd semester (student) | none (faculty-only notices) | permission | yes, no faculty notice returned |
| s010 | parking sticker application form | none | no_answer | no: it returns notices, because hybrid always answers |

The one(s) my final config still gets wrong, and why: s006 asks in Bangla about installing software, but IIT-2026-084
is in English. bm25 finds no shared words, and the dense model does not rank it in the top 10, so the merged list
misses it. s010 has no answer, but hybrid always returns something (`min_score` is 0).

## My own test

In `tests/test_examples.py`:

1. `test_partly_replaced_notice_stays_findable`: "CSE 4101 midterm date" must find IIT-2026-088 in the top 10. It
   protects my D4 choice: with `drop_superseded: true` it fails.
2. `test_date_slice_does_not_get_worse`: date slice recall must stay at least 0.90. It fails with `retriever: bm25`
   (date recall 0.70) and with `drop_superseded: true`, and passes with my final config (1.00).

Both tests were written and run before setting the final config: they failed on the earlier settings and pass now.

## Final result

```
questions 60   Recall@10 0.89 (+0.13)   MRR 0.72 (+0.05)   no-answer 0.00 (-0.60)   stale 0.09 (+0.03)   16.3 ms/query

slice              n          recall             MRR
bangla             7    1.00 (+0.00)    0.93 (+0.10)
bangla→english     8    0.38 (+0.38)    0.25 (+0.25)
banglish           7    0.86 (+0.26)    0.58 (+0.08)
course_code        6    1.00 (+0.00)    0.78 (+0.01)
date               6    1.00 (+0.60)    0.51 (+0.25)
english            9    1.00 (+0.00)    0.94 (-0.06)
permission         3    1.00 (+0.00)    1.00 (+0.00)
stale              3    1.00 (+0.00)    1.00 (+0.00)
table              4    1.00 (+0.00)    0.88 (+0.00)
```

The final run has 60 questions (50 given + my 10). Gate in `tests/test_retrieval_gate.py`: `BASELINE = 0.887`
(exact Recall@10 of the final config on the 60 questions).

## Agent log

| What the agent did | What I checked |
|---|---|
| Ran the baseline and all D1 options | compared Recall@10, MRR, no-answer and stale; chose `stem` |
| Set `tokenizer: stem`, ran the D2 options | chose `heading` |
| Set `chunker: heading`, installed the dense model, ran the D3 options | chose `hybrid` |
| Set `retriever: hybrid`, ran D4 with `--misses`, opened IIT-2026-083, 088 and 117 | found that 117 only changes CSE 4115; chose `false` |
| Added s001 to s010 to `visible.jsonl` and printed the rank of each | checked each label against the notice text |
| Wrote two tests in `tests/test_examples.py`, ran them with the old settings (fail) and the final config (pass) | both fail without my choices and pass with them |
| Set `BASELINE = 0.887` and ran `pytest -q` | 12 passed, 1 skipped |
