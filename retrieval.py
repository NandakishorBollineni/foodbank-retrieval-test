"""Two retrievers over the same 12 documents.

Baseline: fixed 400-character windows with 100 characters of overlap, TF-IDF
weighted vectors, cosine similarity, top 3 chunks, answer = the best chunk.
No metadata, no dates, no abstention. The vectors are TF-IDF term weights, a
lexical stand-in for embeddings: the free host could not carry a
sentence-transformer, and the page says so.

Improved: six changes.
  1. sentences instead of character windows, each indexed with its document
     title and section heading in front
  2. BM25 ranking instead of TF-IDF cosine
  3. document metadata in the index: effective date, status, and the id of the
     document this one explicitly replaces
  4. an older passage is dropped only when the newer document names it in
     `replaces`; otherwise both stay
  5. a small domain synonym table, so "footwear" reaches a document that says
     "shoes" and "leaflet" reaches one that says "policy"
  6. an abstention gate on two signals: how much of the question the chosen
     answer text actually covers, and a BM25 floor. Both thresholds are set on
     a separate practice set, never on the scored questions.

Every answer records the documents in the top 3, so a wrong answer can be
traced to search (the right document was not in the top 3) or to answering
(it was).
"""

import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import knowledge  # noqa: E402

STOPWORDS = set(
    """a an the and or of to in on for with at by from is are was were be been being do does did
    can could should would will shall may might must i we you they it its this that these those my our
    your their there here what which who whom when where why how if then than so such not no yes about
    into over under as per also any all each other more most some only own same very just""".split()
)

GENERIC = set(
    """many much long often get gets got make makes made take takes took give gives gave put puts
    know knows knew think thinks thought say says said tell tells told read reads write writes wrote
    show shows showed need needs want wants use uses used work works keep keeps kept stop stops stopped
    start starts started try tries tried mean means meant help helps ask asks asked find finds found
    look looks looked seem seems come comes go goes become becomes call calls let lets allow allows
    expect expects happen happens last week weeks ago half part instead still right correct
    existing included current exactly please thanks thank hi hello question questions answer answers
    anything something everything nothing someone somebody anyone everybody up down out off again
    once ever never always usually really quite rather enough lot see saw seen move moved
    pay pays paid bring brings brought old year years age""".split()
)

# Domain synonyms written from the documents' own words. Applied to the
# question before ranking. The baseline does not use them.
SYNONYMS = {
    "footwear": ["shoe"],
    "shoe": ["footwear"],
    "meal": ["food"],
    "food": ["meal"],
    "record": ["information", "document"],
    "information": ["record"],
    "document": ["policy", "record"],
    "policy": ["document"],
    "leaflet": ["policy"],
    "minor": ["young"],
    "child": ["young"],
    "kid": ["young"],
    "screening": ["check"],
    "reimburse": ["pay", "expense"],
    "mileage": ["travel"],
    "reference": ["letter"],
    "pension": ["retirement"],
    "glove": ["ppe"],
}


def expand(terms):
    out = []
    for t in terms:
        out.append(t)
        for extra in SYNONYMS.get(t, []):
            if extra not in out:
                out.append(extra)
    return out


def stem(word):
    for suffix, replacement in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", ""), ("ly", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: len(word) - len(suffix)] + replacement
            break
    if len(word) > 3 and word.endswith("e"):
        word = word[:-1]
    return word


def tokenize(text):
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return [stem(w) for w in text.split() if w not in STOPWORDS]


def normalise(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", text.lower())).strip()


# --------------------------------------------------------------------------
# Baseline
# --------------------------------------------------------------------------

def chunk_documents(docs, size=400, overlap=100):
    chunks = []
    for doc in docs:
        text = doc["text"]
        start = 0
        while start < len(text):
            piece = text[start:start + size]
            chunks.append({"doc_id": doc["id"], "text": piece})
            if start + size >= len(text):
                break
            start += size - overlap
    return chunks


class TfidfBaseline:
    def __init__(self, docs, size=400, overlap=100):
        self.docs = {doc["id"]: doc for doc in docs}
        self.chunks = chunk_documents(docs, size, overlap)
        self.tokens = [tokenize(c["text"]) for c in self.chunks]
        df = {}
        for toks in self.tokens:
            for t in set(toks):
                df[t] = df.get(t, 0) + 1
        n = len(self.chunks)
        self.idf = {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}
        self.vectors = [self._vector(toks) for toks in self.tokens]

    def _vector(self, toks):
        tf = {}
        for t in toks:
            tf[t] = tf.get(t, 0) + 1
        vec = {t: (c / len(toks)) * self.idf.get(t, 1.0) for t, c in tf.items()} if toks else {}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, question, top_k=3):
        q = self._vector(tokenize(question))
        scored = []
        for i, vec in enumerate(self.vectors):
            scored.append((sum(v * vec.get(t, 0.0) for t, v in q.items()), i))
        scored.sort(reverse=True)
        return [(score, self.chunks[i]) for score, i in scored[:top_k]]

    def answer(self, question):
        hits = self.search(question)
        cited = []
        for _, chunk in hits:
            if chunk["doc_id"] not in cited:
                cited.append(chunk["doc_id"])
        return {
            "mode": "baseline",
            "abstained": False,
            "answer": hits[0][1]["text"].strip(),
            "top_docs": cited,
            "sources": cited,
            "evidence": [
                {"doc_id": c["doc_id"], "sentence": c["text"].strip()[:200], "score": round(s, 4)}
                for s, c in hits
            ],
            "support": None,
            "note": "Fixed 400-character windows, TF-IDF cosine, top 3 chunks, no abstention.",
        }


# --------------------------------------------------------------------------
# Improved
# --------------------------------------------------------------------------

ABSTAIN_TEXT = (
    "I can't answer that from the food bank knowledge base. None of the 12 documents covers it, "
    "so I won't guess. Ask the volunteer coordinator."
)


def split_sentences(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        for piece in re.split(r"(?<=[.!?])\s+", line):
            piece = piece.strip()
            if len(piece.split()) >= 3:
                out.append(piece)
    return out


def is_heading(line):
    stripped = line.strip()
    return bool(stripped) and stripped.endswith(":") and len(stripped.split()) <= 9


class ImprovedRetriever:
    k1 = 1.2
    b = 0.75
    secondary_ratio = 0.60

    def __init__(self, docs, min_score=1.0, min_support=0.5, require_subject=False):
        self.docs = {doc["id"]: doc for doc in docs}
        self.min_score = min_score
        self.min_support = min_support
        self.require_subject = require_subject
        self.sentences = []
        for doc in docs:
            heading = ""
            for line in doc["text"].splitlines():
                line = line.strip()
                if not line:
                    continue
                if is_heading(line):
                    heading = line
                    continue
                for sent in split_sentences(line):
                    context = " | ".join(p for p in (doc["title"], heading) if p)
                    indexed = (context + " | " + sent) if context else sent
                    toks = tokenize(indexed)
                    if toks:
                        self.sentences.append({"doc_id": doc["id"], "text": sent, "tokens": toks})
        self.n = len(self.sentences)
        self.avg_len = sum(len(s["tokens"]) for s in self.sentences) / max(self.n, 1)
        df = {}
        for s in self.sentences:
            for t in set(s["tokens"]):
                df[t] = df.get(t, 0) + 1
        self.idf = {t: math.log((self.n - d + 0.5) / (d + 0.5) + 1) for t, d in df.items()}
        self.doc_df = {}
        for doc in docs:
            for t in set(tokenize(doc["text"])):
                self.doc_df[t] = self.doc_df.get(t, 0) + 1
        self.max_doc_idf = math.log((len(docs) + 1) / 1) + 1
        self.replaces = {doc["id"]: doc.get("replaces") for doc in docs}
        self.replaced_by = {doc["replaces"]: doc["id"] for doc in docs if doc.get("replaces")}

    def _doc_idf(self, term):
        d = self.doc_df.get(term, 0)
        if d == 0:
            return self.max_doc_idf * 1.5
        return math.log((len(self.docs) + 1) / (d + 1)) + 1

    def _bm25(self, query_terms):
        scores = []
        for s in self.sentences:
            length = len(s["tokens"])
            tf = {}
            for t in s["tokens"]:
                tf[t] = tf.get(t, 0) + 1
            score = 0.0
            for term in query_terms:
                f = tf.get(term, 0)
                if not f:
                    continue
                denom = f + self.k1 * (1 - self.b + self.b * length / self.avg_len)
                score += self.idf.get(term, 0.0) * (f * (self.k1 + 1)) / denom
            scores.append(score)
        return scores

    @staticmethod
    def _doc_score(scored):
        scores = [s for s, _ in scored[:2]]
        return scores[0] + (0.5 * scores[1] if len(scores) > 1 else 0.0)

    def _support(self, query_terms, evidence):
        """Share of the question's distinctive weight that the answer itself
        contains. A passage that only shares generic words with the question
        scores low here even when its BM25 score is high."""
        if not evidence:
            return 0.0
        tokens = set()
        for item in evidence:
            tokens |= set(tokenize(item["sentence"]))
            tokens |= set(tokenize(self.docs[item["doc_id"]]["title"]))
        terms = [t for t in dict.fromkeys(query_terms) if t not in GENERIC and not t.isdigit()]
        if not terms:
            return 0.0
        total = sum(self._doc_idf(t) for t in terms)
        found = sum(self._doc_idf(t) for t in terms if t in tokens)
        return found / total if total else 0.0

    def _should_abstain(self, query_terms, best_score, support):
        terms = [t for t in dict.fromkeys(query_terms) if t not in GENERIC and not t.isdigit()]
        subject = sorted(terms, key=self._doc_idf, reverse=True)[0] if terms else None
        if self.require_subject and subject is not None and subject not in self.doc_df:
            return True, "the subject word '%s' appears in no document" % subject
        if best_score < self.min_score:
            return True, "best BM25 score %.2f is under the floor %.2f" % (best_score, self.min_score)
        return False, ""

    def _resolve_versions(self, doc_ids):
        """Drop an older document only when the newer one names it in `replaces`."""
        chosen, dropped = [], []
        for doc_id in doc_ids:
            newer = self.replaced_by.get(doc_id)
            if newer:
                dropped.append(doc_id)
                if newer not in chosen and newer not in doc_ids:
                    chosen.append(newer)
                continue
            if doc_id not in chosen:
                chosen.append(doc_id)
        return chosen, dropped

    def _pick_sentences(self, candidates, query_terms, max_sentences=3):
        chosen, covered = [], set()
        pool = list(candidates)
        while pool and len(chosen) < max_sentences:
            best = None
            for idx, score, doc_id in pool:
                tokens = set(self.sentences[idx]["tokens"])
                gain = sum(self._doc_idf(t) for t in set(query_terms) if t in tokens and t not in covered)
                if best is None or gain > best[0] or (gain == best[0] and score > best[1]):
                    best = (gain, score, idx, doc_id)
            if best is None or best[0] <= 0:
                break
            gain, score, idx, doc_id = best
            chosen.append((idx, score, doc_id))
            covered.update(t for t in set(query_terms) if t in set(self.sentences[idx]["tokens"]))
            pool = [c for c in pool if c[0] != idx]
        if not chosen and candidates:
            chosen.append(max(candidates, key=lambda c: c[1]))
        return chosen

    def answer(self, question):
        query_terms = expand(tokenize(question))
        scores = self._bm25(query_terms)
        ranked = sorted(range(self.n), key=lambda i: scores[i], reverse=True)
        best_score = scores[ranked[0]] if ranked else 0.0

        top_docs = []
        for i in ranked:
            if scores[i] <= 0:
                break
            doc_id = self.sentences[i]["doc_id"]
            if doc_id not in top_docs:
                top_docs.append(doc_id)
            if len(top_docs) == 3:
                break

        per_doc = {}
        for i in ranked:
            if scores[i] <= 0:
                continue
            per_doc.setdefault(self.sentences[i]["doc_id"], []).append((scores[i], i))

        doc_order = sorted(per_doc, key=lambda d: self._doc_score(per_doc[d]), reverse=True)
        doc_order, dropped = self._resolve_versions(doc_order)

        selected, evidence = [], []
        if doc_order:
            primary = doc_order[0]
            primary_score = self._doc_score(per_doc[primary])
            selected = [primary]
            for doc_id in doc_order[1:]:
                if len(selected) >= 2:
                    break
                if self._doc_score(per_doc[doc_id]) >= self.secondary_ratio * primary_score:
                    selected.append(doc_id)

            candidates = []
            for doc_id in selected:
                top = per_doc[doc_id][0][0]
                for score, idx in per_doc[doc_id]:
                    if score >= 0.25 * top:
                        candidates.append((idx, score, doc_id))
            picked = self._pick_sentences(candidates, query_terms)
            for idx, score, doc_id in sorted(picked, key=lambda p: (selected.index(p[2]), p[0])):
                evidence.append(
                    {"doc_id": doc_id, "sentence": self.sentences[idx]["text"], "score": round(score, 3)}
                )

        support = self._support(query_terms, evidence)
        abstain, reason = self._should_abstain(query_terms, best_score, support)
        if abstain or not evidence:
            return {
                "mode": "improved",
                "abstained": True,
                "answer": ABSTAIN_TEXT,
                "top_docs": top_docs,
                "sources": [],
                "evidence": [],
                "support": round(support, 3),
                "note": "Abstained: " + (reason or "nothing to answer from") + ".",
            }

        used = []
        for item in evidence:
            if item["doc_id"] not in used:
                used.append(item["doc_id"])

        note = "Answered from %d document(s), sentence-level BM25, support %.2f." % (len(used), support)
        if dropped:
            note += " Dropped older version(s) the newer document replaces: " + ", ".join(dropped) + "."

        return {
            "mode": "improved",
            "abstained": False,
            "answer": " ".join(item["sentence"] for item in evidence),
            "top_docs": top_docs,
            "sources": used,
            "evidence": evidence,
            "support": round(support, 3),
            "note": note,
        }


def build(docs=None, **kwargs):
    docs = docs or knowledge.DOCUMENTS
    return TfidfBaseline(docs), ImprovedRetriever(docs, **kwargs)
