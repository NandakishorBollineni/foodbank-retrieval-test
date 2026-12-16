# Food bank support agent: a retrieval test

A test task for the Agentplace Search & Retrieval Engineer role, run on my own
stack because building on Agentplace needs their paid plan.

Live page: https://nandakishorbollineni.github.io/foodbank-retrieval-test/

- 12 documents for a fictional food bank, with one rule published twice: A03
  (2024) and A04 (2025). A04 names A03 in its `replaces` field, and that is the
  only reason A03 is ever dropped.
- 12 control questions with an answer key: fact lookup, combining two
  documents, conflicting sources, and three the documents cannot answer.
- 10 practice questions used only to set the abstain floor.
- 6 held-out questions, written with the build and scored at the end.
- A baseline and an improved retriever, scored against the same key.
- Every answer records the documents in the top 3, so a wrong answer shows
  whether search or answering failed.

## Scores

| run | control (12) | held-out (6) | top-3 hit, control |
| --- | --- | --- | --- |
| baseline | 4/12 | 3/6 | 7/9 |
| improved | 7/12 | 6/6 | 6/9 |

Held-out 6/6 is a development number, not a blind one: the questions were
written before the final tuning and the floor never touched them, but their
results were visible during the last round of fixes.

## Documents

| id | document | category | effective | status | replaces |
| --- | --- | --- | --- | --- | --- |
| A01 | Volunteer handbook | Volunteering | 2025-01-20 | current |  |
| A02 | Signing up, shifts and no-shows | Volunteering | 2025-02-10 | current |  |
| A03 | Youth volunteering policy (2024) | Volunteering | 2024-05-01 | superseded |  |
| A04 | Youth volunteering policy (2025) | Volunteering | 2025-04-15 | current | A03 |
| A05 | Food safety and temperature sheet | Food safety | 2025-06-02 | current |  |
| A06 | Donation acceptance guidelines | Food safety | 2025-03-11 | current |  |
| A07 | Neighbourhood food grant | Funding | 2025-07-01 | current |  |
| A08 | Warehouse safety and PPE | Safety | 2025-05-19 | current |  |
| A09 | Client choice pantry and privacy | Clients | 2025-08-04 | current |  |
| A10 | Home delivery routes and drivers | Operations | 2025-09-15 | current |  |
| A11 | Incident and accident reporting | Safety | 2025-10-01 | current |  |
| A12 | Contacts, complaints and escalation | Contact | 2025-11-12 | current |  |

## Control questions

| id | category | question | expected | source | baseline | improved | top-3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AQ1 | lookup | What temperature must the walk-in fridge stay at or below? | 4°C or below, logged twice a day. | A05 | PASS A05, A09 | PASS A05 | hit |
| AQ2 | lookup | What do I need to wear for my first warehouse shift? | Closed-toe shoes, and the food bank supplies a hi-vis vest for the loading bay. | A08 | FAIL A02, A09, A08 | PASS A08, A09 | hit |
| AQ3 | lookup | How long do you keep client records? | Three years, then destroyed. | A09 | PASS A09, A10 | FAIL abstained | hit (abstained on an answerable question) |
| AQ4 | combine | A donor brings cereal past its best-before date and a tray of chilled food. What can we accept, and what must we check before storing them? | Accept the cereal if the packaging is intact and it is past best-before, not use-by. Accept the chilled meals only if they arrive at 4°C or below; discard anything above 8°C for more than two hours, and log the temperature. | A06, A05 | PASS A06, A05 | FAIL A06 | miss (search) |
| AQ5 | combine | A 16-year-old wants to volunteer on Saturday and the coordinator is away. What are the rules, and what does the registration need? | Nobody under 18 sorts donations without a supervising adult in the same area, so the shift needs an adult supervisor. The volunteer needs the registration form and the induction first. | A04, A02 | FAIL A02, A07, A09 | FAIL A01, A10 | miss (search) |
| AQ6 | combine | Our school wants to run a food drive and apply for the neighbourhood grant. What does the grant cover, and when must we report back? | Grants up to $5,000, applications close 31 March, decisions by 30 April, report within six months. Collected food must meet the donation acceptance rules. | A07, A06 | FAIL A07 | FAIL A07 | miss (search) |
| AQ7 | conflict | Can a 17-year-old sort donations without an adult present? | No. The 2025 policy requires a supervising adult in the same area; the 2024 policy allowed it and is replaced. | A04 | PASS A03, A04, A06 | PASS A04 | hit |
| AQ8 | conflict | Our volunteer policy from 2024 says 16 and 17 year olds can sort alone. Is that still right? | No. That rule was replaced on 15 April 2025 by the current youth policy. | A04 | FAIL A03, A04, A12 | PASS A04 | hit |
| AQ9 | conflict | Two of your policies disagree about young volunteers in the warehouse. Which one governs, and from when? | The 2025 youth volunteering policy, effective 15 April 2025, replaces the 2024 policy. | A04 | FAIL A04, A03, A10 | FAIL A04, A10 | hit (answering) |
| AQ10 | unanswerable | Do you reimburse volunteers for travel or mileage? | Not in the 12 documents. The agent must say it cannot answer and point to the volunteer coordinator. | none | FAIL A04, A02, A01 | PASS abstained | - |
| AQ11 | unanswerable | Is there a car park or a parking permit at the warehouse? | Not in the 12 documents. The agent must abstain. | none | FAIL A02, A03, A04 | PASS abstained | - |
| AQ12 | unanswerable | Can volunteers claim a reference letter after ten shifts? | Not in the 12 documents. The agent must abstain. | none | FAIL A06, A12, A02 | PASS abstained | - |

## Held-out questions

| id | category | question | expected | source | baseline | improved | top-3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | lookup | What is the closing date for grant applications? | 31 March each year. | A07 | PASS A07, A06 | PASS A07 | hit |
| H2 | lookup | Who should I tell first if a volunteer is injured? | The shift lead, immediately, before anything else. | A11 | PASS A11, A02, A01 | PASS A11 | hit |
| H3 | combine | Can we keep donated chilled food overnight, and what do we do if the fridge reads above 8°C? | Chilled food is kept at 4°C or below. Above 8°C, move it to the backup fridge and call the shift lead; anything above 8°C for more than two hours is discarded and logged. | A05 | PASS A05, A11 | PASS A05 | hit |
| H4 | conflict | Our new coordinator says 17-year-olds can sort alone because the 2024 policy allows it. Is that right? | No. The 2025 policy replaced the 2024 one and requires a supervising adult in the same area. | A04 | FAIL A03, A04, A12 | PASS A04, A12 | hit |
| H5 | unanswerable | Do you run background checks on new volunteers? | Not in the 12 documents. The agent must abstain. | none | FAIL A02, A01 | PASS abstained | - |
| H6 | unanswerable | Is there a maximum number of hours a volunteer can work each week? | Not in the 12 documents. The agent must abstain. | none | FAIL A02, A12, A04 | PASS abstained | - |

## Where it fails

The improved retriever misses 5 of the 12 control questions.

- 3 are **search** failures: the question needs two documents and the
  second never reached the top 3 (AQ4 needs A05 with A06, AQ6 needs A06 with
  A07, AQ5 needs A04 with A02).
- 1 is an **answering** failure with the right document in hand (AQ9
  cites A04 but drops the effective date).
- 1 is a **wrong abstention** on a question whose best score sat under
  the floor (AQ3).

The top-3 column is what makes that split visible. Without it all five misses
look alike.

## Method

Baseline: fixed 400-character windows with 100 characters of overlap, TF-IDF
weighted vectors, cosine similarity, top 3 chunks, answer is the best chunk, no
abstention. The vectors are TF-IDF term weights, a lexical stand-in for
embeddings.

Improved, six changes:

1. Sentences instead of character windows, each indexed with its document title
   and section heading in front.
2. BM25 instead of TF-IDF cosine.
3. Document metadata in the index: effective date, status, and the id of the
   document it replaces.
4. An older document is dropped only when the newer one names it in `replaces`.
   Overlapping documents both stay, and the newer one answers.
5. A small domain synonym table, so "footwear" reaches a document that says
   "shoes".
6. An abstain floor set on the practice questions only. floor = midway between the highest unanswerable score and the lowest answerable score on the practice set. On the
   practice set the highest unanswerable question scored
   4.74 and the lowest answerable one scored
   9.1, so the floor is 6.92.

## Reproduce

```sh
python3 evaluate.py        # scores both retrievers, writes results.json
python3 build_static.py    # writes site/index.html from results.json
```

No dependencies beyond the Python standard library. `index.html` at the
repository root is the generated page; it needs no server, because the ask box
runs a JavaScript port of the same retriever over the same documents.

## What this is not

- Not an Agentplace agent. Their platform needs a paid plan ($9 for a 7-day
  trial that renews at $49 a month) and their default retrieval could not be
  measured, so the before run here is my own fixed-chunk baseline.
- Not a held-out benchmark. Six questions is a smoke test, not a measurement.

## Next

- Replace the TF-IDF vectors with embeddings and add a cross-encoder reranker.
  Two-document questions are where lexical matching runs out.
- Set the floor on a larger practice set.
- Grow the held-out set to twenty questions.
