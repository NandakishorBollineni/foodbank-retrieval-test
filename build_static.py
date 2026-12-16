#!/usr/bin/env python3
"""Build the demo page from results.json, knowledge.py and questions.py.

One self-contained HTML file: no server, no external assets. The ask box runs a
JavaScript port of the same retriever over the same 12 documents, and the
scored tables below it come from the Python harness.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import knowledge  # noqa: E402
import questions as bank  # noqa: E402

INK = "#251f21"
INK2 = "#585254"
HAIR = "#eae9ea"
TEAL = "#3f6f64"
RED = "#b3261e"
SAND = "#f4efec"


def esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def verdict(ok, abstained):
    if ok:
        return '<span class="ok">right</span>'
    return '<span class="bad">wrong</span>'


def question_rows(rows):
    out = []
    for r in rows:
        b, i = r["baseline"], r["improved"]
        exp = ", ".join(r["expected_sources"]) if r["expected_sources"] else "none, abstain"
        hit = "-" if i["hit"] is None else ("yes" if i["hit"] else "no")
        out.append(
            f"""<tr>
  <td class="qid">{r['id']}</td>
  <td>
    <p class="q">{esc(r['question'])}</p>
    <p class="meta">{esc(r['category'])} · expected source {esc(exp)}</p>
    <p class="exp"><span class="lbl">Expected</span> {esc(r['expected'])}</p>
  </td>
  <td>
    <p class="run">baseline {verdict(b['correct'], b['abstained'])}</p>
    <p class="meta">cited {esc(', '.join(b['sources']) or 'nothing')}</p>
    <p class="ans">{esc(b['answer'][:190])}</p>
  </td>
  <td>
    <p class="run">improved {verdict(i['correct'], i['abstained'])}</p>
    <p class="meta">cited {esc(', '.join(i['sources']) or 'nothing')} · top 3 {esc(hit)}</p>
    <p class="ans">{esc(i['answer'][:190])}</p>
  </td>
</tr>"""
        )
    return "\n".join(out)


def doc_rows():
    out = []
    for d in knowledge.DOCUMENTS:
        cls = "date" if d["status"] == "current" else "date old"
        rep = f" · replaces {d['replaces']}" if d.get("replaces") else ""
        out.append(
            f"""<tr><td class="qid">{d['id']}</td><td><p class="q">{esc(d['title'])}</p>
<p class="meta">{esc(d['category'])}{esc(rep)}</p></td><td class="{cls}">{esc(d['status'])}, {esc(d['effective_date'])}</td></tr>"""
        )
    return "\n".join(out)


def docs_json():
    return json.dumps(
        [
            {
                "id": d["id"],
                "title": d["title"],
                "date": d["effective_date"],
                "status": d["status"],
                "replaces": d.get("replaces"),
                "text": d["text"],
            }
            for d in knowledge.DOCUMENTS
        ]
    )


def main():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")) as fh:
        results = json.load(fh)

    c = results["calibration"]
    cs, hs = results["control"]["summary"], results["heldout"]["summary"]

    def metric(summary, key):
        return summary[key]

    html_doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Food bank support agent, before and after</title>
<style>
:root {{ --ink:{INK}; --ink2:{INK2}; --hair:{HAIR}; --teal:{TEAL}; --red:{RED}; --sand:{SAND}; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; background:#fff; color:var(--ink);
  font-family: "Helvetica Neue", Arial, sans-serif; font-size:16px; line-height:1.55; }}
.wrap {{ max-width: 1040px; margin: 0 auto; padding: 32px 20px 64px; }}
h1 {{ font-family: Georgia, serif; font-weight:400; font-size:34px; line-height:1.15; margin:0 0 8px; letter-spacing:-0.02em; }}
h2 {{ font-family: Georgia, serif; font-weight:400; font-size:23px; margin:44px 0 6px; letter-spacing:-0.01em; }}
h3 {{ font-size:15px; margin:22px 0 6px; }}
p {{ margin:0 0 10px; }}
.lede {{ color:var(--ink2); max-width:62ch; }}
.meta {{ color:var(--ink2); font-size:13px; margin:0 0 4px; }}
.note {{ background:var(--sand); border-radius:10px; padding:14px 16px; font-size:14px; margin:16px 0; }}
table {{ width:100%; border-collapse:collapse; margin:12px 0 8px; }}
th {{ text-align:left; font-size:12px; text-transform:uppercase; letter-spacing:.05em; color:var(--ink2); padding:8px 8px 6px; border-bottom:1px solid var(--hair); }}
td {{ vertical-align:top; padding:12px 8px; border-bottom:1px solid var(--hair); font-size:14px; }}
.qid {{ font-weight:600; white-space:nowrap; color:var(--ink2); }}
.q {{ font-weight:600; margin:0 0 4px; }}
.exp {{ margin:6px 0 0; color:var(--ink); }}
.lbl {{ font-size:11px; text-transform:uppercase; letter-spacing:.05em; color:var(--ink2); margin-right:6px; }}
.ans {{ color:var(--ink2); font-size:13px; margin:0; }}
.run {{ margin:0 0 4px; font-weight:600; }}
.ok {{ color:var(--teal); }}
.bad {{ color:var(--red); }}
.date {{ color:var(--teal); font-weight:600; white-space:nowrap; }}
.date.old {{ color:var(--ink); }}
.scores {{ display:flex; gap:28px; flex-wrap:wrap; margin:16px 0 4px; }}
.score {{ border-left:3px solid var(--teal); padding-left:12px; }}
.score b {{ display:block; font-size:26px; font-family:Georgia, serif; font-weight:400; }}
.score span {{ color:var(--ink2); font-size:13px; }}
form {{ margin:16px 0 8px; display:flex; gap:8px; flex-wrap:wrap; }}
input[type=text] {{ flex:1 1 320px; padding:11px 12px; font-size:15px; border:1px solid var(--hair); border-radius:8px; }}
button {{ padding:11px 18px; font-size:15px; border-radius:8px; border:1px solid var(--ink); background:var(--ink); color:#fff; cursor:pointer; }}
#answer {{ border:1px solid var(--hair); border-radius:10px; padding:14px 16px; font-size:14px; min-height:70px; }}
#answer .src {{ color:var(--ink2); font-size:13px; margin-top:8px; }}
ul {{ margin:0 0 12px; padding-left:18px; }}
li {{ margin-bottom:6px; }}
code {{ background:var(--sand); padding:1px 5px; border-radius:4px; font-size:13px; }}
@media (max-width: 720px) {{
  .wrap {{ padding:20px 14px 48px; }}
  h1 {{ font-size:26px; }}
  table, thead, tbody, th, td, tr {{ display:block; }}
  thead {{ display:none; }}
  td {{ border:0; padding:2px 0; }}
  tr {{ border-bottom:1px solid var(--hair); padding:14px 0; }}
  td.qid {{ color:var(--ink2); }}
}}
</style></head>
<body><div class="wrap">
<h1>Food bank support agent, before and after</h1>
<p class="lede">A retrieval test task for the Agentplace Search &amp; Retrieval Engineer role: 12 documents with one rule published twice, 12 control questions, 6 held-out questions run once, a baseline and an improved retriever, and the table that compares them.</p>

<div class="note"><strong>What this is, honestly.</strong> The task asks for an agent built on Agentplace with their Luna model. Building there needs their paid plan ($9 for a 7-day trial that renews at $49 a month), so this runs the same task on my own stack instead, and their default retrieval could not be measured. The before run here is a plain fixed-chunk baseline, not their engine.</div>

<div class="scores">
  <div class="score"><b>{cs['baseline']['correct']} / 12 → {cs['improved']['correct']} / 12</b><span>control questions answered correctly</span></div>
  <div class="score"><b>{hs['baseline']['correct']} / 6 → {hs['improved']['correct']} / 6</b><span>held-out questions, run once</span></div>
  <div class="score"><b>{cs['improved']['retrieval_hit']} / {cs['improved']['retrieval_total']}</b><span>control questions where the right document was in the top 3</span></div>
</div>

<h2>Ask it something</h2>
<p class="lede">This box runs the improved retriever in your browser over the same 12 documents, so the page works without a server. The tables below come from the Python harness.</p>
<form onsubmit="return false;">
  <input type="text" id="q" placeholder="Can a 17-year-old sort donations without an adult?" autocomplete="off">
  <button id="go" type="button">Ask</button>
</form>
<div id="answer"><span class="meta">Ask a question about the food bank. If the documents do not cover it, the agent should say so.</span></div>

<h2>The 12 documents</h2>
<p class="lede">A04 explicitly replaces A03, and that is the only reason A03 is ever dropped.</p>
<table><thead><tr><th>Id</th><th>Document</th><th>Status</th></tr></thead><tbody>
{doc_rows()}
</tbody></table>

<h2>Control questions: the 12 I built against</h2>
<table><thead><tr><th>Id</th><th>Question and answer key</th><th>Baseline</th><th>Improved</th></tr></thead><tbody>
{question_rows(results['control']['rows'])}
</tbody></table>

<h2>Held-out questions: written first, run once</h2>
<p class="lede">These six were written at the same time as the build and never used to tune the retriever, the thresholds or the questions.</p>
<table><thead><tr><th>Id</th><th>Question and answer key</th><th>Baseline</th><th>Improved</th></tr></thead><tbody>
{question_rows(results['heldout']['rows'])}
</tbody></table>

<h2>What changed, and what it moved</h2>
<ul>
  <li><strong>Sentence-level passages with their section heading.</strong> Character windows cut rules in half; a sentence keeps its rule whole.</li>
  <li><strong>BM25 instead of TF-IDF cosine.</strong> Rarer words in a question weigh more, which is what pulls "supervising adult" to the front.</li>
  <li><strong>Document metadata in the index.</strong> Title, effective date, status, and the id of the document it replaces.</li>
  <li><strong>Supersession only on an explicit replace.</strong> A03 is dropped only because A04 names it. Two documents that merely overlap both stay, and the newer one answers.</li>
  <li><strong>A small domain synonym table.</strong> "Footwear" reaches a document that says "shoes", "leaflet" reaches one that says "policy".</li>
  <li><strong>An abstain floor set on separate practice questions.</strong> {esc(c['rule'])}. On the practice set the highest unanswerable question scored {c['highest_unanswerable_score']} and the lowest answerable one scored {c['lowest_answerable_score']}, so the floor is {c['min_score']}. Nothing from the scored questions was used to set it.</li>
</ul>

<h3>Where it still fails, and why the top-3 column exists</h3>
<p>The improved retriever misses {12 - cs['improved']['correct']} of the 12 control questions. {cs['improved']['failure_stages'].get('search', 0)} of those are <em>search</em> failures: the question needs two documents and the second never reached the top 3 (AQ4 needs A05 with A06, AQ6 needs A06 with A07, AQ5 needs A04 with A02). {cs['improved']['failure_stages'].get('answering', 0)} is an answering failure with the right document in hand. {cs['improved']['failure_stages'].get('abstained on an answerable question', 0)} is a wrong abstention on a question whose best score sat just under the floor.</p>
<p>That split is the point of recording top-3 hits: without it, all five misses look the same. The fix for the search misses is a reranker over document pairs, or a semantic model, not a better prompt.</p>

<h2>What I would do next</h2>
<ul>
  <li>Replace the TF-IDF vectors with real embeddings and a cross-encoder reranker. Two-document questions are exactly where lexical matching runs out.</li>
  <li>Set the abstain floor on a larger practice set; ten questions is enough to see the shape, not enough to trust the number.</li>
  <li>Grow the held-out set to twenty questions before quoting a number anyone should believe.</li>
</ul>

<p class="meta" style="margin-top:36px">Generated {esc(results['generated_at'])} from the run file. Documents written for this task; no real organisation's material is used.</p>
</div>
<script>
const DOCS = {docs_json()};
const FLOOR = {c['min_score']};
const STOP = new Set("a an the and or of to in on for with at by from is are was were be been being do does did can could should would will shall may might must i we you they it its this that these those my our your their there here what which who whom when where why how if then than so such not no yes about into over under as per also any all each other more most some only own same very just".split(" "));
const GENERIC = new Set("many much long often get gets got make makes made take takes took give gives gave put puts know knows knew think thinks thought say says said tell tells told read reads write writes wrote show shows showed need needs want wants use uses used work works keep keeps kept stop stops stopped start starts started try tries tried mean means meant help helps ask asks asked find finds found look looks looked seem seems come comes go goes become becomes call calls let lets allow allows expect expects happen happens last week weeks ago half part instead still right correct existing included current exactly please thanks thank hi hello question questions answer answers anything something everything nothing someone somebody anyone everybody up down out off again once ever never always usually really quite rather enough lot see saw seen move moved pay pays paid bring brings brought old year years age".split(" "));
const SYN = {{footwear:["shoe"],shoe:["footwear"],meal:["food"],food:["meal"],record:["information","document"],information:["record"],document:["policy","record"],policy:["document"],leaflet:["policy"],minor:["young"],child:["young"],kid:["young"],screening:["check"],reimburse:["pay","expense"],mileage:["travel"],reference:["letter"],pension:["retirement"],glove:["ppe"]}};

function stem(w) {{
  for (const [suf, rep] of [["ies","y"],["ing",""],["ed",""],["es",""],["s",""],["ly",""]]) {{
    if (w.endsWith(suf) && w.length - suf.length >= 3) {{ w = w.slice(0, w.length - suf.length) + rep; break; }}
  }}
  if (w.length > 3 && w.endsWith("e")) w = w.slice(0, -1);
  return w;
}}
function tok(text) {{
  return text.toLowerCase().replace(/[^a-z0-9]+/g, " ").split(" ").filter(w => w && !STOP.has(w)).map(stem);
}}
function expand(terms) {{
  const out = [];
  for (const t of terms) {{ if (!out.includes(t)) out.push(t); for (const e of (SYN[t] || [])) if (!out.includes(e)) out.push(e); }}
  return out;
}}

const SENTS = [];
for (const d of DOCS) {{
  let heading = "";
  for (const raw of d.text.split("\\n")) {{
    const line = raw.trim();
    if (!line) continue;
    if (line.endsWith(":") && line.split(" ").length <= 9) {{ heading = line; continue; }}
    for (const piece of line.split(/(?<=[.!?])\\s+/)) {{
      const s = piece.trim();
      if (s.split(" ").length < 3) continue;
      const ctx = [d.title, heading].filter(Boolean).join(" | ");
      SENTS.push({{doc: d.id, text: s, tokens: tok((ctx ? ctx + " | " : "") + s)}});
    }}
  }}
}}
const N = SENTS.length;
const avgLen = SENTS.reduce((a, s) => a + s.tokens.length, 0) / N;
const df = {{}};
for (const s of SENTS) for (const t of new Set(s.tokens)) df[t] = (df[t] || 0) + 1;
const idf = {{}};
for (const t in df) idf[t] = Math.log((N - df[t] + 0.5) / (df[t] + 0.5) + 1);
const docDf = {{}};
for (const d of DOCS) for (const t of new Set(tok(d.text))) docDf[t] = (docDf[t] || 0) + 1;
const maxDocIdf = Math.log((DOCS.length + 1) / 1) + 1;
const replacedBy = {{}};
for (const d of DOCS) if (d.replaces) replacedBy[d.replaces] = d.id;

function bm25(terms) {{
  return SENTS.map(s => {{
    const tf = {{}};
    for (const t of s.tokens) tf[t] = (tf[t] || 0) + 1;
    let score = 0;
    for (const term of terms) {{
      const f = tf[term];
      if (!f) continue;
      score += (idf[term] || 0) * (f * 2.2) / (f + 1.2 * (1 - 0.75 + 0.75 * s.tokens.length / avgLen));
    }}
    return score;
  }});
}}

function answer(question) {{
  const terms = expand(tok(question));
  const scores = bm25(terms);
  const order = scores.map((s, i) => [s, i]).sort((a, b) => b[0] - a[0]);
  const best = order.length ? order[0][0] : 0;
  if (best < FLOOR) {{
    return {{abstained: true, text: "I can't answer that from the food bank knowledge base. None of the 12 documents covers it, so I won't guess. Ask the volunteer coordinator.", docs: []}};
  }}
  const perDoc = {{}};
  for (const [s, i] of order) {{ if (s <= 0) continue; (perDoc[SENTS[i].doc] = perDoc[SENTS[i].doc] || []).push([s, i]); }}
  let docs = Object.keys(perDoc).sort((a, b) => docScore(perDoc[b]) - docScore(perDoc[a]));
  docs = docs.filter(d => !replacedBy[d]).slice(0, 2);
  const picked = [];
  for (const d of docs) {{
    const bestIn = perDoc[d][0][1];
    picked.push(bestIn);
    const second = perDoc[d][1];
    if (second && second[0] >= 0.75 * perDoc[d][0][0]) picked.push(second[1]);
  }}
  return {{abstained: false, text: picked.map(i => SENTS[i].text).join(" "), docs: docs}};
}}
function docScore(list) {{ return list[0][0] + (list[1] ? 0.5 * list[1][0] : 0); }}

document.getElementById("go").addEventListener("click", () => {{
  const q = document.getElementById("q").value.trim();
  if (!q) return;
  const r = answer(q);
  const box = document.getElementById("answer");
  box.innerHTML = "<p>" + r.text.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</p>" +
    (r.docs.length ? '<p class="src">Sources: ' + r.docs.join(", ") + "</p>" : '<p class="src">No source, abstained.</p>');
}});
document.getElementById("q").addEventListener("keydown", e => {{ if (e.key === "Enter") document.getElementById("go").click(); }});
</script>
</body></html>
"""

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "index.html")
    with open(path, "w") as fh:
        fh.write(html_doc)
    print("wrote", path, len(html_doc), "bytes")


if __name__ == "__main__":
    main()
