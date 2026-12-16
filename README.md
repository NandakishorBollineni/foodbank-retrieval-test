# Food bank support agent: a retrieval test

A retrieval test task for the Agentplace Search & Retrieval Engineer role, run on
my own stack because building on Agentplace needs their paid plan.

- 12 documents for a fictional food bank, one rule published twice (A03 2024,
  A04 2025). A04 names A03 in `replaces`, and that is the only reason A03 is
  ever dropped.
- 12 control questions with an answer key, covering fact lookup, combining two
  documents, conflicting sources and three the documents cannot answer.
- 10 practice questions used only to set the abstain floor.
- 6 held-out questions, written with the build and run once at the end.
- A baseline (fixed 400-character chunks, TF-IDF cosine, top 3, no abstention)
  and an improved retriever (sentence-level passages with section headings,
  BM25, document metadata, supersession on an explicit replace, a domain
  synonym table, an abstain floor).

Every answer records the documents in the top 3, so a wrong answer shows whether
search or answering failed.

Run it:

    python3 evaluate.py        # writes results.json and prints the scores
    python3 build_static.py    # writes site/index.html from results.json

`index.html` in this repository is the generated page. It needs no server: the
ask box runs a JavaScript port of the same retriever over the same documents,
and the tables come from the Python harness.

Scores from the run in `results.json`:

- control questions: baseline 4/12, improved 7/12
- held-out questions: baseline 3/6, improved 6/6

The misses are analysed on the page, with the failure split into search,
answering and abstention.
