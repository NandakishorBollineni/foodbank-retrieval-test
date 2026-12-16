"""Runs the harness: calibrate the abstain thresholds on the practice set,
then score the 12 control questions and the 6 held-out questions once.

Scoring is mechanical:
  correct        an abstention question is correct only if the retriever
                 abstained; an answerable one is correct when the answer
                 contains every fragment in the answer key and cites every
                 document the key names.
  retrieval hit  every document the answer key names was in the top 3.
  failure stage  search when the right document was not in the top 3,
                 answering when it was but the answer still failed.
"""

import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import knowledge  # noqa: E402
import questions as bank  # noqa: E402
import retrieval  # noqa: E402


def score(result, q):
    cited = result["sources"]
    top = result["top_docs"]
    hit = all(s in top for s in q["sources"]) if q["sources"] else None
    if q["expect_abstain"]:
        correct = result["abstained"]
    else:
        text = retrieval.normalise(result["answer"])
        missing = [m for m in q["must_contain"] if retrieval.normalise(m) not in text]
        missing_sources = [s for s in q["sources"] if s not in cited]
        correct = (not result["abstained"]) and not missing and not missing_sources
    stage = None
    if not correct:
        if q["expect_abstain"]:
            stage = "answered a question the documents do not cover"
        elif result["abstained"]:
            stage = "abstained on an answerable question"
        elif not hit:
            stage = "search"
        else:
            stage = "answering"
    return {"correct": correct, "hit": hit, "stage": stage}


def row(q, base, imp):
    b, i = score(base, q), score(imp, q)
    return {
        "id": q["id"],
        "category": q["category"],
        "question": q["question"],
        "expected": q["expected"],
        "expected_sources": q["sources"],
        "baseline": {
            "answer": retrieval.normalise(base["answer"])[:240],
            "sources": base["sources"],
            "top_docs": base["top_docs"],
            "abstained": base["abstained"],
            **b,
        },
        "improved": {
            "answer": retrieval.normalise(imp["answer"])[:240],
            "sources": imp["sources"],
            "top_docs": imp["top_docs"],
            "abstained": imp["abstained"],
            **i,
        },
    }


def summarise(rows):
    def block(key):
        total = len(rows)
        correct = sum(1 for r in rows if r[key]["correct"])
        hits = [r for r in rows if r["expected_sources"]]
        hit = sum(1 for r in hits if r[key]["hit"])
        stages = {}
        for r in rows:
            if not r[key]["correct"]:
                stages[r[key]["stage"]] = stages.get(r[key]["stage"], 0) + 1
        return {
            "correct": correct,
            "total": total,
            "retrieval_hit": hit,
            "retrieval_total": len(hits),
            "failure_stages": stages,
        }

    return {"baseline": block("baseline"), "improved": block("improved")}


def calibrate():
    """Set the abstain floor on the practice set only.

    The floor is placed midway between the highest BM25 score any unanswerable
    practice question reaches and the lowest score an answerable one reaches.
    That is the widest gap the practice set offers between "the documents have
    this" and "they do not", and it uses nothing from the scored questions.
    """
    probe = retrieval.ImprovedRetriever(
        knowledge.DOCUMENTS, min_score=0.0, min_support=0.0, require_subject=False
    )
    scored = []
    for q in bank.PRACTICE:
        result = probe.answer(q["question"])
        best = max(probe._bm25(retrieval.expand(retrieval.tokenize(q["question"]))))
        scored.append((q, result, best, score(result, q)["correct"]))

    answerable = [s for s in scored if not s[0]["expect_abstain"] and s[3]]
    unanswerable = [s for s in scored if s[0]["expect_abstain"]]
    floor = 1.0
    gap = (None, None)
    if answerable and unanswerable:
        lowest_answerable = min(s[2] for s in answerable)
        highest_unanswerable = max(s[2] for s in unanswerable)
        floor = round(max(0.5, (lowest_answerable + highest_unanswerable) / 2), 2)
        gap = (lowest_answerable, highest_unanswerable)

    def practice_accuracy(require_subject):
        retriever = retrieval.ImprovedRetriever(
            knowledge.DOCUMENTS, min_score=floor, min_support=0.0,
            require_subject=require_subject,
        )
        correct = 0
        rows = []
        for q in bank.PRACTICE:
            result = retriever.answer(q["question"])
            ok = score(result, q)["correct"]
            correct += 1 if ok else 0
            rows.append({
                "id": q["id"], "question": q["question"], "expect_abstain": q["expect_abstain"],
                "abstained": result["abstained"], "correct": ok,
                "bm25": round(max(retriever._bm25(retrieval.expand(retrieval.tokenize(q["question"])))), 2),
                "note": result["note"],
            })
        return correct, rows

    plain, plain_rows = practice_accuracy(False)
    with_subject, subject_rows = practice_accuracy(True)
    require_subject = with_subject > plain
    correct, rows = (with_subject, subject_rows) if require_subject else (plain, plain_rows)

    return {
        "min_score": floor,
        "min_support": 0.0,
        "require_subject": require_subject,
        "lowest_answerable_score": round(gap[0], 2) if gap[0] is not None else None,
        "highest_unanswerable_score": round(gap[1], 2) if gap[1] is not None else None,
        "practice_correct": correct,
        "practice_total": len(bank.PRACTICE),
        "practice_rows": rows,
        "rule": "floor = midway between the highest unanswerable score and the lowest answerable score on the practice set",
    }


def run():
    calib = calibrate()
    baseline, improved = retrieval.build(
        knowledge.DOCUMENTS,
        min_score=calib["min_score"],
        min_support=calib["min_support"],
        require_subject=calib["require_subject"],
    )
    control = []
    for q in bank.CONTROL:
        control.append(row(q, baseline.answer(q["question"]), improved.answer(q["question"])))
    heldout = []
    for q in bank.HELDOUT:
        heldout.append(row(q, baseline.answer(q["question"]), improved.answer(q["question"])))

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "documents": len(knowledge.DOCUMENTS),
        "calibration": calib,
        "control": {"summary": summarise(control), "rows": control},
        "heldout": {"summary": summarise(heldout), "rows": heldout},
        "before_run": (
            "Agentplace's own default retrieval could not be measured: building an agent needs a paid plan, "
            "and the account could not be signed in without the owner's phone. The baseline below stands in "
            "for the before run."
        ),
    }


if __name__ == "__main__":
    results = run()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(path, "w") as fh:
        json.dump(results, fh, indent=2)
    c = results["calibration"]
    print("calibration: floor=%.2f require_subject=%s practice %d/%d (answerable low %.2f, unanswerable high %.2f)"
          % (c["min_score"], c["require_subject"], c["practice_correct"], c["practice_total"],
             c["lowest_answerable_score"], c["highest_unanswerable_score"]))
    for name in ("control", "heldout"):
        s = results[name]["summary"]
        print(name, "baseline %d/%d hit %d/%d | improved %d/%d hit %d/%d"
              % (s["baseline"]["correct"], s["baseline"]["total"], s["baseline"]["retrieval_hit"],
                 s["baseline"]["retrieval_total"], s["improved"]["correct"], s["improved"]["total"],
                 s["improved"]["retrieval_hit"], s["improved"]["retrieval_total"]))
        print("   stages:", s["improved"]["failure_stages"])
        for r in results[name]["rows"]:
            print("   ", r["id"], "B" + ("+" if r["baseline"]["correct"] else "-"),
                  "I" + ("+" if r["improved"]["correct"] else "-"),
                  "hit" if r["improved"]["hit"] else "miss",
                  "|", (r["improved"]["stage"] or "")[:28], "|", r["improved"]["sources"])
