"""Web UI to edit platinum ground truth (FastAPI + Tailwind CDN + inline JS).

Run from ``server/``:

  python -m training.eval.platinum_ui
  # or: ./platinum-editor.zsh

Open http://127.0.0.1:8765/

Use **Accept training gold as platinum** to persist the SFT gold as the platinum row without editing the textarea.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from training.platinum_store import (
    default_platinum_path,
    load_platinum,
    remove_platinum,
    upsert_platinum,
)
from training.prompts.ticket_user_prompt import (
    build_messages_from_generic_row,
    ticket_prompt_text_from_messages,
)
from training.train.generate_batch import gold_text

app = FastAPI(title="Platinum editor")


def _here() -> Path:
    return Path(__file__).resolve().parents[2]


def _list_datasets() -> list[dict[str, Any]]:
    here = _here()
    processed = here / "data" / "processed"
    if not processed.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for p in sorted(processed.iterdir()):
        if not p.is_dir() or p.name.startswith("."):
            continue
        sft = p / "sft"
        if not sft.is_dir():
            continue
        splits = [sp for sp in ("train", "val", "test") if (sft / f"{sp}.jsonl").is_file()]
        if splits:
            out.append({"id": p.name, "splits": splits})
    return out


def _load_split_rows(dataset_id: str, split: str) -> list[dict[str, Any]]:
    here = _here()
    path = here / "data" / "processed" / dataset_id / "sft" / f"{split}.jsonl"
    if not path.is_file():
        raise HTTPException(status_code=404, detail=f"Not found: {path}")
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


class PlatinumBody(BaseModel):
    ideal_response: str


@app.get("/api/datasets")
def api_datasets() -> dict[str, Any]:
    return {"datasets": _list_datasets()}


@app.get("/api/rows")
def api_rows(dataset: str, split: str, approach: str = "A") -> dict[str, Any]:
    if approach not in ("A", "B", "C", "D"):
        raise HTTPException(status_code=400, detail="approach must be A, B, C, or D")
    raw = _load_split_rows(dataset, split)
    platinum = load_platinum(default_platinum_path(_here()))
    items: list[dict[str, Any]] = []
    for i, row in enumerate(raw):
        try:
            msgs = build_messages_from_generic_row(row, approach=approach)
        except ValueError:
            continue
        ex: dict[str, Any] = {"messages": msgs, "ticket_id": row.get("ticket_id")}
        tid = ex.get("ticket_id") if isinstance(ex.get("ticket_id"), int) else None
        tp = ticket_prompt_text_from_messages(msgs) if isinstance(msgs, list) else ""
        tg = gold_text(ex)
        pideal: str | None = None
        if isinstance(tid, int) and tid in platinum:
            pideal = platinum[tid].ideal_response
        items.append(
            {
                "index": i,
                "ticket_id": tid,
                "ticket_prompt": tp,
                "training_gold": tg,
                "platinum_ideal": pideal,
            }
        )
    return {"dataset": dataset, "split": split, "approach": approach, "items": items}


@app.get("/api/platinum")
def api_platinum_get() -> dict[str, Any]:
    rows = load_platinum(default_platinum_path(_here()))
    return {
        "rows": [r.to_json_obj() for r in sorted(rows.values(), key=lambda r: r.ticket_id)],
        "count": len(rows),
    }


@app.put("/api/platinum/{ticket_id}")
def api_platinum_put(ticket_id: int, body: PlatinumBody) -> dict[str, Any]:
    path = default_platinum_path(_here())
    row = upsert_platinum(path, ticket_id=ticket_id, ideal_response=body.ideal_response, source="manual")
    return row.to_json_obj()


@app.delete("/api/platinum/{ticket_id}")
def api_platinum_delete(ticket_id: int) -> dict[str, Any]:
    path = default_platinum_path(_here())
    ok = remove_platinum(path, ticket_id)
    return {"removed": ok}


PAGE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Platinum editor</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900 min-h-screen">
  <div class="max-w-6xl mx-auto px-4 py-6">
    <h1 class="text-2xl font-bold mb-2">Platinum ground truth</h1>
    <p class="text-sm text-slate-600 mb-4">Edit manual gold per ticket. Saves to <code class="bg-slate-200 px-1 rounded">data/evaluations/platinum/platinum.jsonl</code>.</p>
    <div id="stats" class="grid grid-cols-1 md:grid-cols-3 gap-3 mb-6 text-sm"></div>
    <div class="flex flex-wrap gap-3 mb-4 items-end">
      <label class="flex flex-col text-sm">Dataset
        <select id="dataset" class="border rounded px-2 py-1 min-w-[12rem]"></select>
      </label>
      <label class="flex flex-col text-sm">Split
        <select id="split" class="border rounded px-2 py-1"></select>
      </label>
      <label class="flex flex-col text-sm">Approach
        <select id="approach" class="border rounded px-2 py-1">
          <option value="A">A (full thread)</option>
          <option value="B">B (summary)</option>
          <option value="C">C (multi-turn thread)</option>
          <option value="D">D (multi-turn summary)</option>
        </select>
      </label>
      <label class="flex flex-col text-sm">Filter
        <select id="filter" class="border rounded px-2 py-1">
          <option value="all">All</option>
          <option value="missing">Missing platinum only</option>
          <option value="platinum">Platinum only</option>
        </select>
      </label>
      <button type="button" id="load" class="bg-slate-800 text-white px-3 py-1 rounded text-sm">Load</button>
    </div>
    <div class="flex gap-2 mb-4 items-center">
      <button type="button" id="prev" class="border px-3 py-1 rounded text-sm">Prev</button>
      <span id="pos" class="text-sm text-slate-600"></span>
      <button type="button" id="next" class="border px-3 py-1 rounded text-sm">Next</button>
      <span id="saveStatus" class="text-xs text-slate-500 ml-4"></span>
    </div>
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <div>
        <h2 class="font-semibold mb-1">Request</h2>
        <pre id="req" class="text-xs bg-white border rounded p-3 whitespace-pre-wrap max-h-64 overflow-auto"></pre>
        <h2 class="font-semibold mt-4 mb-1">Training gold (read-only)</h2>
        <pre id="tg" class="text-xs bg-slate-100 border rounded p-3 whitespace-pre-wrap max-h-64 overflow-auto"></pre>
      </div>
      <div>
        <div class="flex flex-wrap items-center gap-2 mb-1">
          <h2 class="font-semibold">Platinum ideal response</h2>
          <button type="button" id="acceptBtn" title="Reviewed: store training gold as platinum without editing"
            class="bg-emerald-700 hover:bg-emerald-800 text-white px-3 py-1 rounded text-sm">Accept training gold as platinum</button>
        </div>
        <textarea id="plat" rows="14" class="w-full border rounded p-2 text-sm font-mono"></textarea>
        <div class="mt-3 flex gap-2">
          <button type="button" id="removeBtn" class="border border-red-300 text-red-800 px-3 py-1 rounded text-sm">Remove platinum</button>
        </div>
      </div>
    </div>
  </div>
<script>
const state = { items: [], filtered: [], idx: 0, debounce: null, delDebounce: null };

async function refreshStats(inScope, platinumCount) {
  const pr = await fetch('/api/platinum');
  const pj = await pr.json();
  const globalPlatinum = pj.count;
  document.getElementById('stats').innerHTML = `
    <div class="bg-white border rounded p-3"><div class="text-slate-500">Requests in scope</div><div class="text-xl font-semibold">${inScope}</div></div>
    <div class="bg-white border rounded p-3"><div class="text-slate-500">Platinum answers (global)</div><div class="text-xl font-semibold">${globalPlatinum}</div></div>
    <div class="bg-white border rounded p-3"><div class="text-slate-500">In scope with platinum</div><div class="text-xl font-semibold">${platinumCount}</div></div>
  `;
}

function applyFilter() {
  const f = document.getElementById('filter').value;
  let arr = state.items.slice();
  if (f === 'missing') arr = arr.filter(x => x.platinum_ideal == null);
  else if (f === 'platinum') arr = arr.filter(x => x.platinum_ideal != null);
  state.filtered = arr;
  state.idx = 0;
  showCurrent();
}

function showCurrent() {
  const arr = state.filtered;
  const pos = document.getElementById('pos');
  if (!arr.length) {
    pos.textContent = '0 / 0';
    document.getElementById('req').textContent = '';
    document.getElementById('tg').textContent = '';
    document.getElementById('plat').value = '';
    return;
  }
  if (state.idx >= arr.length) state.idx = arr.length - 1;
  if (state.idx < 0) state.idx = 0;
  const it = arr[state.idx];
  pos.textContent = (state.idx + 1) + ' / ' + arr.length + ' (ticket_id ' + it.ticket_id + ')';
  document.getElementById('req').textContent = it.ticket_prompt || '';
  document.getElementById('tg').textContent = it.training_gold || '';
  const plat = it.platinum_ideal != null ? it.platinum_ideal : (it.training_gold || '');
  document.getElementById('plat').value = plat;
}

async function loadRows() {
  const ds = document.getElementById('dataset').value;
  const sp = document.getElementById('split').value;
  const ap = document.getElementById('approach').value;
  const r = await fetch('/api/rows?dataset=' + encodeURIComponent(ds) + '&split=' + encodeURIComponent(sp) + '&approach=' + encodeURIComponent(ap));
  if (!r.ok) { alert('Failed to load rows'); return; }
  const j = await r.json();
  state.items = j.items;
  let inPlat = 0;
  for (const it of state.items) if (it.platinum_ideal != null) inPlat++;
  await refreshStats(state.items.length, inPlat);
  applyFilter();
}

function scheduleSave() {
  const st = document.getElementById('saveStatus');
  st.textContent = 'Saving…';
  if (state.debounce) clearTimeout(state.debounce);
  state.debounce = setTimeout(doSave, 1000);
}

async function acceptAsPlatinum() {
  const arr = state.filtered;
  if (!arr.length) return;
  const it = arr[state.idx];
  const tg = it.training_gold || '';
  if (state.debounce) { clearTimeout(state.debounce); state.debounce = null; }
  document.getElementById('saveStatus').textContent = 'Saving…';
  document.getElementById('plat').value = tg;
  const r = await fetch('/api/platinum/' + it.ticket_id, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ideal_response: tg })
  });
  if (!r.ok) { document.getElementById('saveStatus').textContent = 'Save failed'; return; }
  it.platinum_ideal = tg;
  document.getElementById('saveStatus').textContent = 'Saved';
  let inPlat = 0;
  for (const x of state.items) if (x.platinum_ideal != null) inPlat++;
  await refreshStats(state.items.length, inPlat);
}

async function doSave() {
  const arr = state.filtered;
  if (!arr.length) return;
  const it = arr[state.idx];
  const body = document.getElementById('plat').value;
  const r = await fetch('/api/platinum/' + it.ticket_id, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ideal_response: body })
  });
  if (!r.ok) { document.getElementById('saveStatus').textContent = 'Save failed'; return; }
  it.platinum_ideal = body;
  document.getElementById('saveStatus').textContent = 'Saved';
  const pr = await fetch('/api/platinum');
  const pj = await pr.json();
  let inPlat = 0;
  for (const x of state.items) if (x.platinum_ideal != null) inPlat++;
  await refreshStats(state.items.length, inPlat);
}

function scheduleDelete() {
  if (state.delDebounce) clearTimeout(state.delDebounce);
  state.delDebounce = setTimeout(doDelete, 1000);
}

async function doDelete() {
  const arr = state.filtered;
  if (!arr.length) return;
  const it = arr[state.idx];
  const r = await fetch('/api/platinum/' + it.ticket_id, { method: 'DELETE' });
  const j = await r.json();
  if (!j.removed) return;
  it.platinum_ideal = null;
  document.getElementById('plat').value = document.getElementById('tg').textContent;
  document.getElementById('saveStatus').textContent = 'Removed';
  let inPlat = 0;
  for (const x of state.items) if (x.platinum_ideal != null) inPlat++;
  await refreshStats(state.items.length, inPlat);
  applyFilter();
}

document.getElementById('plat').addEventListener('input', scheduleSave);
document.getElementById('acceptBtn').addEventListener('click', acceptAsPlatinum);
document.getElementById('removeBtn').addEventListener('click', scheduleDelete);
document.getElementById('prev').addEventListener('click', () => { state.idx--; showCurrent(); });
document.getElementById('next').addEventListener('click', () => { state.idx++; showCurrent(); });
document.getElementById('filter').addEventListener('change', () => { applyFilter(); });
document.getElementById('load').addEventListener('click', loadRows);

(async () => {
  const r = await fetch('/api/datasets');
  const j = await r.json();
  const dsSel = document.getElementById('dataset');
  const spSel = document.getElementById('split');
  dsSel.innerHTML = '';
  for (const d of j.datasets) {
    const o = document.createElement('option');
    o.value = d.id;
    o.textContent = d.id;
    dsSel.appendChild(o);
  }
  function fillSplits() {
    const id = dsSel.value;
    const d = j.datasets.find(x => x.id === id);
    spSel.innerHTML = '';
    if (!d) return;
    for (const s of d.splits) {
      const o = document.createElement('option');
      o.value = s;
      o.textContent = s;
      spSel.appendChild(o);
    }
    if (d.splits.includes('val')) spSel.value = 'val';
  }
  dsSel.addEventListener('change', fillSplits);
  fillSplits();
  document.getElementById('approach').addEventListener('change', () => { loadRows(); });
  await loadRows();
})();
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return PAGE_HTML


def main() -> None:
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="info")


if __name__ == "__main__":
    main()
