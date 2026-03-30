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
    platinum_path_for_approach,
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
        splits = [sp for sp in ("train", "val", "test", "excluded") if (sft / f"{sp}.jsonl").is_file()]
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
    excluded: bool = False


@app.get("/api/datasets")
def api_datasets() -> dict[str, Any]:
    return {"datasets": _list_datasets()}


def _platinum_path_for_ui(approach: str) -> Path:
    """Return the correct platinum store path for the given approach string.

    Phase 2 approaches (``multi-turn``, ``summarize``) use per-approach stores.
    Legacy approaches (``A``, ``B``, ``C``, ``D``) fall back to the single shared store.
    """
    here = _here()
    if approach in ("multi-turn", "summarize"):
        return platinum_path_for_approach(here, approach)
    return default_platinum_path(here)


@app.get("/api/rows")
def api_rows(dataset: str, split: str, approach: str = "multi-turn") -> dict[str, Any]:
    """Return SFT rows with platinum data for the given dataset/split/approach.

    ``approach`` is one of ``multi-turn``, ``summarize`` (Phase 2) or the legacy
    values ``A``, ``B``, ``C``, ``D``.  Phase 2 approaches load from the
    approach-specific platinum store; legacy values use the shared store.
    """
    valid_approaches = {"multi-turn", "summarize", "A", "B", "C", "D"}
    if approach not in valid_approaches:
        raise HTTPException(status_code=400, detail=f"approach must be one of {sorted(valid_approaches)}")
    raw = _load_split_rows(dataset, split)
    platinum_store_path = _platinum_path_for_ui(approach)
    platinum = load_platinum(platinum_store_path)

    # Map Phase 2 approaches to legacy C/D for build_messages_from_generic_row
    _approach_alias = {"multi-turn": "C", "summarize": "D"}
    msg_approach = _approach_alias.get(approach, approach)

    items: list[dict[str, Any]] = []
    for i, row in enumerate(raw):
        try:
            msgs = build_messages_from_generic_row(row, approach=msg_approach)
        except ValueError:
            continue
        ex: dict[str, Any] = {"messages": msgs, "ticket_id": row.get("ticket_id")}
        tid = ex.get("ticket_id") if isinstance(ex.get("ticket_id"), int) else None
        tp = ticket_prompt_text_from_messages(msgs) if isinstance(msgs, list) else ""
        tg = gold_text(ex)
        platinum_excluded = False
        pideal: str | None = None
        pstored: str | None = None
        if isinstance(tid, int) and tid in platinum:
            pr = platinum[tid]
            platinum_excluded = pr.excluded
            pstored = pr.ideal_response
            if not pr.excluded:
                pideal = pr.ideal_response
        items.append(
            {
                "index": i,
                "ticket_id": tid,
                "ticket_prompt": tp,
                "training_gold": tg,
                "platinum_ideal": pideal,
                "platinum_excluded": platinum_excluded,
                "platinum_stored_ideal": pstored,
            }
        )
    return {
        "dataset": dataset,
        "split": split,
        "approach": approach,
        "platinum_store": str(platinum_store_path),
        "items": items,
    }


@app.get("/api/platinum")
def api_platinum_get(approach: str = "multi-turn") -> dict[str, Any]:
    """Return all platinum rows for the given approach store."""
    path = _platinum_path_for_ui(approach)
    rows = load_platinum(path)
    return {
        "approach": approach,
        "platinum_store": str(path),
        "rows": [r.to_json_obj() for r in sorted(rows.values(), key=lambda r: r.ticket_id)],
        "count": len(rows),
    }


@app.put("/api/platinum/{ticket_id}")
def api_platinum_put(ticket_id: int, body: PlatinumBody, approach: str = "multi-turn") -> dict[str, Any]:
    """Upsert a platinum row in the given approach store."""
    path = _platinum_path_for_ui(approach)
    row = upsert_platinum(
        path,
        ticket_id=ticket_id,
        ideal_response=body.ideal_response,
        source="manual",
        excluded=body.excluded,
    )
    return row.to_json_obj()


@app.delete("/api/platinum/{ticket_id}")
def api_platinum_delete(ticket_id: int, approach: str = "multi-turn") -> dict[str, Any]:
    """Remove a platinum row from the given approach store."""
    path = _platinum_path_for_ui(approach)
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
    <p class="text-sm text-slate-600 mb-4">Edit manual gold per ticket. Saves to <code class="bg-slate-200 px-1 rounded">data/platinum/platinum.jsonl</code>.</p>
    <div id="stats" class="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6 text-sm"></div>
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
      <button type="button" id="load" class="bg-slate-800 text-white px-3 py-1 rounded text-sm">Load</button>
    </div>
    <div class="mb-4">
      <div class="text-sm font-medium text-slate-700 mb-2">Filter</div>
      <div class="flex flex-wrap gap-2" id="filterBar">
        <button type="button" data-filter="all" class="filterBtn border rounded px-3 py-1 text-sm bg-slate-800 text-white">All</button>
        <button type="button" data-filter="missing" class="filterBtn border rounded px-3 py-1 text-sm">Missing platinum</button>
        <button type="button" data-filter="platinum" title="Rows with platinum ideal text or marked excluded (still editable)"
          class="filterBtn border rounded px-3 py-1 text-sm">Curated</button>
        <button type="button" data-filter="excluded" class="filterBtn border rounded px-3 py-1 text-sm">Excluded only</button>
        <button type="button" data-filter="short" class="filterBtn border rounded px-3 py-1 text-sm">Training gold &lt; 50 chars</button>
      </div>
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
          <span id="excludedBadge" class="hidden text-xs font-semibold uppercase tracking-wide text-amber-800 bg-amber-100 border border-amber-300 px-2 py-0.5 rounded">Excluded</span>
          <button type="button" id="acceptBtn" title="Reviewed: store training gold as platinum without editing"
            class="bg-emerald-700 hover:bg-emerald-800 text-white px-3 py-1 rounded text-sm">Accept training gold as platinum</button>
        </div>
        <textarea id="plat" rows="14" class="w-full border rounded p-2 text-sm font-mono"></textarea>
        <label class="mt-3 flex items-start gap-2 text-sm cursor-pointer">
          <input type="checkbox" id="excludeChk" class="mt-1 rounded border-slate-400"/>
          <span><span class="font-medium">Exclude from training &amp; evaluation</span>
          <span class="block text-slate-600 text-xs">Omits all SFT rows for this ticket_id from export-sft splits and from stage 10 eval / batch generation when platinum is loaded.</span></span>
        </label>
        <div class="mt-3 flex gap-2">
          <button type="button" id="removeBtn" class="border border-red-300 text-red-800 px-3 py-1 rounded text-sm">Remove platinum</button>
        </div>
      </div>
    </div>
  </div>
<script>
const LS_KEY = 'supportTrainerPlatinumEditorV1';
const state = {
  items: [], filtered: [], idx: 0, filterMode: 'all',
  saveTimers: {},
  pendingPayload: {},
  saveInflight: new Set(),
  delDebounce: null,
  deleteTargetTid: null,
};

function readLs() {
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch (_e) { return null; }
}

function persistUi() {
  const s = readLs() || {};
  s.dataset = document.getElementById('dataset').value;
  s.split = document.getElementById('split').value;
  s.approach = document.getElementById('approach').value;
  s.filterMode = state.filterMode;
  s.idx = state.idx;
  localStorage.setItem(LS_KEY, JSON.stringify(s));
}

function syncFilterButtons() {
  document.querySelectorAll('.filterBtn').forEach((btn) => {
    const on = btn.getAttribute('data-filter') === state.filterMode;
    btn.classList.toggle('bg-slate-800', on);
    btn.classList.toggle('text-white', on);
    btn.classList.toggle('border-slate-800', on);
  });
}

function trainingGoldLen(x) {
  return String(x.training_gold || '').trim().length;
}

function shouldPreservePlatEditorFor(tid) {
  if (state.pendingPayload[tid]) return true;
  if (state.saveTimers[tid]) return true;
  if (state.saveInflight.has(tid)) return true;
  return false;
}

function applyFilter(opts) {
  opts = opts || {};
  const resetIdx = opts.resetIdx;
  const fromLoad = opts.fromLoad;
  const skipShowIfEditing = opts.skipShowIfEditing;
  const oldTidAtIdx = state.filtered.length && state.idx >= 0 && state.idx < state.filtered.length
    ? state.filtered[state.idx].ticket_id
    : null;
  let arr = state.items.slice();
  const f = state.filterMode;
  if (f === 'missing') arr = arr.filter(x => !x.platinum_excluded && x.platinum_ideal == null);
  else if (f === 'platinum') arr = arr.filter(x => x.platinum_ideal != null || x.platinum_excluded);
  else if (f === 'excluded') arr = arr.filter(x => x.platinum_excluded);
  else if (f === 'short') arr = arr.filter(x => trainingGoldLen(x) < 50);
  state.filtered = arr;
  if (resetIdx) state.idx = 0;
  else if (fromLoad) {
    const saved = readLs();
    const want = saved && typeof saved.idx === 'number' ? saved.idx : 0;
    state.idx = Math.min(Math.max(0, want), Math.max(0, arr.length - 1));
  } else {
    state.idx = Math.min(Math.max(0, state.idx), Math.max(0, arr.length - 1));
  }
  syncFilterButtons();
  const newTidAtIdx = state.filtered.length && state.idx >= 0 && state.idx < state.filtered.length
    ? state.filtered[state.idx].ticket_id
    : null;
  if (skipShowIfEditing && oldTidAtIdx != null && newTidAtIdx === oldTidAtIdx && shouldPreservePlatEditorFor(oldTidAtIdx)) {
    const pos = document.getElementById('pos');
    if (state.filtered.length) {
      const it = state.filtered[state.idx];
      pos.textContent = (state.idx + 1) + ' / ' + state.filtered.length + ' (ticket_id ' + it.ticket_id + ')';
    } else {
      pos.textContent = '0 / 0';
    }
    persistUi();
    return;
  }
  showCurrent();
  persistUi();
}

async function refreshStats(inScope, platinumCount, excludedInScope) {
  const pr = await fetch('/api/platinum');
  const pj = await pr.json();
  const globalPlatinum = pj.count;
  document.getElementById('stats').innerHTML = `
    <div class="bg-white border rounded p-3"><div class="text-slate-500">Requests in scope</div><div class="text-xl font-semibold">${inScope}</div></div>
    <div class="bg-white border rounded p-3"><div class="text-slate-500">Platinum (global)</div><div class="text-xl font-semibold">${globalPlatinum}</div></div>
    <div class="bg-white border rounded p-3"><div class="text-slate-500">In scope w/ platinum gold</div><div class="text-xl font-semibold">${platinumCount}</div></div>
    <div class="bg-white border rounded p-3"><div class="text-slate-500">In scope excluded</div><div class="text-xl font-semibold">${excludedInScope}</div></div>
  `;
}

function platTextareaValue(it) {
  if (it.platinum_excluded && it.platinum_stored_ideal != null) return it.platinum_stored_ideal;
  if (it.platinum_ideal != null) return it.platinum_ideal;
  return it.training_gold || '';
}

function showCurrent() {
  const arr = state.filtered;
  const pos = document.getElementById('pos');
  const ex = document.getElementById('excludeChk');
  if (!arr.length) {
    pos.textContent = '0 / 0';
    document.getElementById('req').textContent = '';
    document.getElementById('tg').textContent = '';
    document.getElementById('plat').value = '';
    ex.checked = false;
    document.getElementById('saveStatus').textContent = '';
    document.getElementById('excludedBadge').classList.add('hidden');
    persistUi();
    return;
  }
  if (state.idx >= arr.length) state.idx = arr.length - 1;
  if (state.idx < 0) state.idx = 0;
  const it = arr[state.idx];
  pos.textContent = (state.idx + 1) + ' / ' + arr.length + ' (ticket_id ' + it.ticket_id + ')';
  document.getElementById('req').textContent = it.ticket_prompt || '';
  document.getElementById('tg').textContent = it.training_gold || '';
  document.getElementById('plat').value = platTextareaValue(it);
  ex.checked = !!it.platinum_excluded;
  document.getElementById('excludedBadge').classList.toggle('hidden', !it.platinum_excluded);
  const st = document.getElementById('saveStatus');
  const curTid = it.ticket_id;
  if (state.pendingPayload[curTid] || state.saveTimers[curTid] || state.saveInflight.has(curTid)) {
    st.textContent = 'Saving…';
  } else {
    st.textContent = '';
  }
  persistUi();
}

function keyboardNavIgnores(el) {
  if (!el || el.nodeType !== 1) return false;
  const tag = el.tagName.toLowerCase();
  if (tag === 'textarea') return true;
  if (tag === 'select') return true;
  if (tag === 'input') {
    const type = (el.type || '').toLowerCase();
    if (type === 'hidden' || type === 'button' || type === 'submit' || type === 'checkbox' || type === 'radio' || type === 'file') return false;
    return true;
  }
  if (el.isContentEditable) return true;
  return false;
}

function navPrev() {
  state.idx--;
  showCurrent();
}

function navNext() {
  state.idx++;
  showCurrent();
}

function clearPendingSaveForTicket(tid) {
  if (state.saveTimers[tid]) {
    clearTimeout(state.saveTimers[tid]);
    state.saveTimers[tid] = null;
  }
  delete state.pendingPayload[tid];
}

async function waitForSaveInflight(tid, maxMs = 30000) {
  const t0 = Date.now();
  while (state.saveInflight.has(tid)) {
    if (Date.now() - t0 > maxMs) break;
    await new Promise((r) => setTimeout(r, 50));
  }
}

async function loadRows() {
  for (const k of Object.keys(state.saveTimers)) {
    if (state.saveTimers[k]) clearTimeout(state.saveTimers[k]);
  }
  state.saveTimers = {};
  state.pendingPayload = {};
  state.saveInflight.clear();
  const ds = document.getElementById('dataset').value;
  const sp = document.getElementById('split').value;
  const ap = document.getElementById('approach').value;
  const r = await fetch('/api/rows?dataset=' + encodeURIComponent(ds) + '&split=' + encodeURIComponent(sp) + '&approach=' + encodeURIComponent(ap));
  if (!r.ok) { alert('Failed to load rows'); return; }
  const j = await r.json();
  state.items = j.items;
  let inPlat = 0;
  let inEx = 0;
  for (const it of state.items) {
    if (it.platinum_ideal != null) inPlat++;
    if (it.platinum_excluded) inEx++;
  }
  await refreshStats(state.items.length, inPlat, inEx);
  applyFilter({ fromLoad: true });
}

function scheduleSave() {
  const arr = state.filtered;
  if (!arr.length) return;
  const tid = arr[state.idx].ticket_id;
  document.getElementById('saveStatus').textContent = 'Saving…';
  state.pendingPayload[tid] = {
    body: document.getElementById('plat').value,
    excluded: document.getElementById('excludeChk').checked,
  };
  if (state.saveTimers[tid]) clearTimeout(state.saveTimers[tid]);
  state.saveTimers[tid] = setTimeout(() => {
    state.saveTimers[tid] = null;
    flushSave(tid);
  }, 1000);
}

async function flushSave(tid) {
  const payload = state.pendingPayload[tid];
  if (!payload) return;
  if (state.saveInflight.has(tid)) {
    if (state.saveTimers[tid]) clearTimeout(state.saveTimers[tid]);
    state.saveTimers[tid] = setTimeout(() => {
      state.saveTimers[tid] = null;
      flushSave(tid);
    }, 250);
    return;
  }
  state.saveInflight.add(tid);
  const snapshot = { body: payload.body, excluded: payload.excluded };
  try {
    const r = await fetch('/api/platinum/' + tid, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ideal_response: snapshot.body, excluded: snapshot.excluded }),
    });
    const curViewTid = state.filtered.length && state.idx >= 0 && state.idx < state.filtered.length
      ? state.filtered[state.idx].ticket_id
      : null;
    if (!r.ok) {
      if (curViewTid === tid) document.getElementById('saveStatus').textContent = 'Save failed';
      return;
    }
    const it = state.items.find((x) => x.ticket_id === tid);
    if (it) {
      it.platinum_stored_ideal = snapshot.body;
      it.platinum_excluded = snapshot.excluded;
      it.platinum_ideal = snapshot.excluded ? null : snapshot.body;
    }
    let inPlat = 0;
    let inEx = 0;
    for (const x of state.items) {
      if (x.platinum_ideal != null) inPlat++;
      if (x.platinum_excluded) inEx++;
    }
    await refreshStats(state.items.length, inPlat, inEx);
    applyFilter({ skipShowIfEditing: true });
    const latest = state.pendingPayload[tid];
    if (!latest || (latest.body === snapshot.body && latest.excluded === snapshot.excluded)) {
      delete state.pendingPayload[tid];
      if (state.filtered[state.idx]?.ticket_id === tid) {
        document.getElementById('saveStatus').textContent = 'Saved';
      }
    } else {
      if (state.saveTimers[tid]) clearTimeout(state.saveTimers[tid]);
      state.saveTimers[tid] = setTimeout(() => {
        state.saveTimers[tid] = null;
        flushSave(tid);
      }, 1000);
    }
  } finally {
    state.saveInflight.delete(tid);
  }
}

async function acceptAsPlatinum() {
  const arr = state.filtered;
  if (!arr.length) return;
  const it = arr[state.idx];
  const tid = it.ticket_id;
  const tg = it.training_gold || '';
  clearPendingSaveForTicket(tid);
  await waitForSaveInflight(tid);
  document.getElementById('saveStatus').textContent = 'Saving…';
  document.getElementById('plat').value = tg;
  document.getElementById('excludeChk').checked = false;
  const r = await fetch('/api/platinum/' + tid, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ideal_response: tg, excluded: false })
  });
  if (!r.ok) { document.getElementById('saveStatus').textContent = 'Save failed'; return; }
  it.platinum_ideal = tg;
  it.platinum_excluded = false;
  it.platinum_stored_ideal = tg;
  document.getElementById('saveStatus').textContent = 'Saved';
  let inPlat = 0;
  let inEx = 0;
  for (const x of state.items) {
    if (x.platinum_ideal != null) inPlat++;
    if (x.platinum_excluded) inEx++;
  }
  await refreshStats(state.items.length, inPlat, inEx);
  applyFilter({ skipShowIfEditing: true });
  persistUi();
}

function scheduleDelete() {
  const arr = state.filtered;
  if (!arr.length) return;
  const tid = arr[state.idx].ticket_id;
  if (state.delDebounce) clearTimeout(state.delDebounce);
  state.deleteTargetTid = tid;
  state.delDebounce = setTimeout(() => {
    state.delDebounce = null;
    const t = state.deleteTargetTid;
    state.deleteTargetTid = null;
    if (t != null) doDelete(t);
  }, 1000);
}

async function doDelete(tid) {
  clearPendingSaveForTicket(tid);
  await waitForSaveInflight(tid);
  const it = state.items.find((x) => x.ticket_id === tid);
  if (!it) return;
  const r = await fetch('/api/platinum/' + tid, { method: 'DELETE' });
  const j = await r.json();
  if (!j.removed) return;
  it.platinum_ideal = null;
  it.platinum_excluded = false;
  it.platinum_stored_ideal = null;
  const viewing = state.filtered[state.idx]?.ticket_id === tid;
  if (viewing) {
    document.getElementById('plat').value = document.getElementById('tg').textContent;
    document.getElementById('excludeChk').checked = false;
    document.getElementById('saveStatus').textContent = 'Removed';
  }
  let inPlat = 0;
  let inEx = 0;
  for (const x of state.items) {
    if (x.platinum_ideal != null) inPlat++;
    if (x.platinum_excluded) inEx++;
  }
  await refreshStats(state.items.length, inPlat, inEx);
  applyFilter({ resetIdx: false, skipShowIfEditing: true });
}

document.getElementById('plat').addEventListener('input', scheduleSave);
document.getElementById('excludeChk').addEventListener('change', () => {
  scheduleSave();
});
document.getElementById('acceptBtn').addEventListener('click', acceptAsPlatinum);
document.getElementById('removeBtn').addEventListener('click', scheduleDelete);
document.getElementById('prev').addEventListener('click', navPrev);
document.getElementById('next').addEventListener('click', navNext);
document.addEventListener('keydown', (ev) => {
  if (keyboardNavIgnores(ev.target)) return;
  if (ev.key === 'ArrowLeft') {
    ev.preventDefault();
    navPrev();
  } else if (ev.key === 'ArrowRight') {
    ev.preventDefault();
    navNext();
  }
});
document.getElementById('load').addEventListener('click', () => { loadRows(); });

document.getElementById('filterBar').addEventListener('click', (ev) => {
  const t = ev.target;
  if (!t || !t.getAttribute || !t.classList.contains('filterBtn')) return;
  const m = t.getAttribute('data-filter');
  if (!m) return;
  state.filterMode = m;
  applyFilter({ resetIdx: true });
});

(async () => {
  const saved = readLs();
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
    const wantSp = saved && saved.split && d.splits.includes(saved.split) ? saved.split : (d.splits.includes('val') ? 'val' : d.splits[0]);
    spSel.value = wantSp;
  }
  if (saved && saved.dataset && j.datasets.some(x => x.id === saved.dataset)) {
    dsSel.value = saved.dataset;
  }
  if (saved && saved.approach && ['A','B','C','D'].includes(saved.approach)) {
    document.getElementById('approach').value = saved.approach;
  }
  if (saved && saved.filterMode && ['all','missing','platinum','excluded','short'].includes(saved.filterMode)) {
    state.filterMode = saved.filterMode;
  }
  dsSel.addEventListener('change', () => { fillSplits(); persistUi(); });
  fillSplits();
  document.getElementById('approach').addEventListener('change', () => { persistUi(); loadRows(); });
  document.getElementById('dataset').addEventListener('change', () => { persistUi(); });
  document.getElementById('split').addEventListener('change', () => { persistUi(); });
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
