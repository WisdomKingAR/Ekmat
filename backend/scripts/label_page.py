"""Writes data/label.html: tick the stored answers that truly answer each question.

Candidates are the 10 nearest rows plus whatever the product would show, in shuffled order
so neither is favoured. Saving downloads a new gold_queries.csv.
"""

import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from app.core.config import BACKEND_DIR, Settings  # noqa: E402
from app.core.embed_client import Param2Client  # noqa: E402
from app.core.text import clean  # noqa: E402
from app.core.thresholds import load_thresholds  # noqa: E402
from app.corpus.store import Corpus  # noqa: E402
from app.features.search.schemas import SearchRequest  # noqa: E402
from app.features.search.service import SearchService  # noqa: E402

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ekmat labelling</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:860px;margin:auto;padding:16px}
section{border-top:2px solid #2f6b2f;padding:12px 0}label{display:flex;gap:10px;border:1px solid #ddd;border-radius:6px;
padding:8px;margin:6px 0;cursor:pointer}label:has(input:checked){background:#e7f2e3}small{color:#555}
input[type=checkbox]{width:22px;height:22px;flex:none}textarea{width:100%;font:inherit}
header{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ccc}button{font:inherit;padding:8px 16px}</style>
<header><b id="count"></b> <button id="save">Save gold_queries.csv</button></header>
<p>Tick <b>every</b> answer that would truly help with the question: right crop, right problem.
If none does, tick "none of these". You may correct the wording of a question. Ticks are kept if you reload.</p>
<div id="list"></div>
<script>
const DATA = __DATA__;
const state = JSON.parse(localStorage.getItem("ekmat-labels") || "{}");
const list = document.getElementById("list");
const done = () => DATA.ask.filter(q => (state[q.id]?.ids || []).length).length;
function save() { localStorage.setItem("ekmat-labels", JSON.stringify(state));
  document.getElementById("count").textContent = done() + " of " + DATA.ask.length + " done"; }
DATA.ask.forEach((q, n) => {
  const s = state[q.id] ||= { ids: [] };
  const box = document.createElement("section");
  box.innerHTML = `<b>${n + 1}. (${q.lang}, ${q.split})</b>`;
  const text = document.createElement("textarea");
  text.value = s.query || q.query; text.oninput = () => { s.query = text.value; save(); };
  box.append(text);
  [...q.candidates, { id: "MISSING", question: "", answer: "None of these answers it", crop: "" }].forEach(c => {
    const label = document.createElement("label"), tick = document.createElement("input"), body = document.createElement("div");
    tick.type = "checkbox"; tick.checked = s.ids.includes(c.id);
    tick.onchange = () => {
      if (!tick.checked) s.ids = s.ids.filter(i => i !== c.id);
      else if (c.id === "MISSING") { s.ids = ["MISSING"]; box.querySelectorAll("input").forEach(i => i.checked = i === tick); }
      else { s.ids = s.ids.filter(i => i !== "MISSING").concat(c.id); box.querySelector("label:last-child input").checked = false; }
      save();
    };
    const answer = document.createElement("div"), meta = document.createElement("small");
    answer.textContent = c.answer; meta.textContent = [c.crop, c.question].filter(Boolean).join(" | ");
    body.append(answer, meta); label.append(tick, body); box.append(label);
  });
  list.append(box);
});
document.getElementById("save").onclick = () => {
  const cell = v => /[",\\n]/.test(v) ? '"' + v.replaceAll('"', '""') + '"' : v;
  const rows = [DATA.columns].concat(DATA.rows.map(r => DATA.columns.map((c, i) => {
    const s = state[r[0]];
    if (c === "query" && s?.query) return s.query.trim();
    if (c === "correct_ids" && s?.ids.length) return s.ids.join(";");
    return r[i];
  })));
  const blob = new Blob(["\\ufeff" + rows.map(r => r.map(cell).join(",")).join("\\r\\n")], { type: "text/csv" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "gold_queries.csv"; a.click();
};
save();
</script>"""


def main() -> None:
    settings = Settings(upstream_timeout_s=60)
    corpus, api = Corpus.load(settings.data_dir), Param2Client(settings)
    with (BACKEND_DIR / "gold" / "gold_queries.csv").open(encoding="utf-8-sig", newline="") as handle:
        columns, *rows = list(csv.reader(handle))
    records = [dict(zip(columns, r)) for r in rows]
    asked = [r for r in records if r["correct_ids"] != "NONE"]
    vectors = api.embed([clean(r["query"]) for r in asked], "query")
    service = SearchService(corpus, api, settings, load_thresholds(settings.data_dir))
    positions = {row.id: i for i, row in enumerate(corpus.rows)}
    everything = np.arange(len(corpus.rows))
    ask = []
    for record, vector in zip(asked, vectors):
        found = [p for p, _ in corpus.top_k(vector, everything, 10)]
        shown = service.rank(vector, SearchRequest(query=record["query"])).groups[:5]
        found += [positions[g.representative.id] for g in shown if positions[g.representative.id] not in found]
        random.Random(record["id"]).shuffle(found)
        ask.append({"id": record["id"], "lang": record["lang"], "split": record["split"], "query": record["query"],
                    "candidates": [{"id": corpus.rows[p].id, "question": clean(corpus.rows[p].question),
                                    "answer": corpus.rows[p].answer, "crop": corpus.rows[p].crop} for p in found]})
    data = json.dumps({"columns": columns, "rows": rows, "ask": ask}, ensure_ascii=False).replace("</", "<\\/")
    out = settings.data_dir / "label.html"
    out.write_text(PAGE.replace("__DATA__", data), encoding="utf-8")
    print(f"{len(ask)} questions, {sum(len(q['candidates']) for q in ask)} candidates -> {out}")


if __name__ == "__main__":
    main()
