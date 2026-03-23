"""Stage 3: LLM-assisted answer selection.

For each ticket in tickets.ndjson, identify which comment is the best agent
reply for use as a training target.  Results are persisted per-experiment under
``data/training/{experiment}/answers.jsonl`` with frozen config and prompt
snapshots so runs are reproducible.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from scripts.zendesk.authors_config import load_author_map

# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------

_REQUIRED_TOP_KEYS = {"experiment", "provider", "generation", "prompt_file", "input", "output_dir", "agent_ids_config"}


def load_config(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    cfg = yaml.safe_load(text)
    if not isinstance(cfg, dict):
        raise SystemExit(f"select-answers: config {path} root must be a YAML mapping")
    missing = _REQUIRED_TOP_KEYS - cfg.keys()
    if missing:
        raise SystemExit(f"select-answers: config {path} missing keys: {', '.join(sorted(missing))}")
    return cfg


# ---------------------------------------------------------------------------
# Experiment folder initialisation (snapshots)
# ---------------------------------------------------------------------------

def init_experiment(cfg: dict[str, Any], cfg_path: Path) -> Path:
    """Create or resume an experiment folder, returning its path."""
    exp_name: str = cfg["experiment"]
    out_dir = Path(cfg["output_dir"]) / exp_name
    out_dir.mkdir(parents=True, exist_ok=True)

    snap_cfg = out_dir / "config.yaml"
    snap_prompt = out_dir / "prompt.txt"

    if not snap_cfg.exists():
        shutil.copy2(cfg_path, snap_cfg)
    else:
        print(f"  Resuming experiment '{exp_name}' (using existing config snapshot)")

    if not snap_prompt.exists():
        src_prompt = Path(cfg["prompt_file"])
        if not src_prompt.is_file():
            raise SystemExit(
                f"select-answers: prompt_file not found: {src_prompt}\n"
                "  Create it or update prompt_file in the config."
            )
        shutil.copy2(src_prompt, snap_prompt)
    else:
        print(f"  Using existing prompt snapshot in {snap_prompt}")

    return out_dir


# ---------------------------------------------------------------------------
# Ticket / comment helpers
# ---------------------------------------------------------------------------

def classify_comments(
    comments: list[dict[str, Any]],
    agent_ids: set[int],
    requester_id: int,
) -> list[str]:
    """Return a list of role labels ('Agent' or 'Customer') for each comment."""
    roles: list[str] = []
    for c in comments:
        aid = c.get("author_id")
        if isinstance(aid, int) and aid in agent_ids:
            roles.append("Agent")
        elif isinstance(aid, int) and aid == requester_id:
            roles.append("Customer")
        elif isinstance(aid, int) and aid not in agent_ids:
            roles.append("Customer")
        else:
            roles.append("Unknown")
    return roles


def format_comments_for_prompt(
    comments: list[dict[str, Any]],
    roles: list[str],
    max_body_chars: int = 2000,
) -> str:
    lines: list[str] = []
    for i, (c, role) in enumerate(zip(comments, roles)):
        visibility = "public" if c.get("public", True) else "private"
        body = (c.get("body") or "").strip()
        if len(body) > max_body_chars:
            body = body[:max_body_chars] + " [truncated]"
        body_oneline = body.replace("\r\n", "\n").replace("\r", "\n")
        lines.append(f"Comment {i} [{role}, {visibility}]: {body_oneline}")
    return "\n\n".join(lines)


# ---------------------------------------------------------------------------
# LLM interaction
# ---------------------------------------------------------------------------

def build_prompt(template: str, ticket: dict[str, Any], formatted_comments: str) -> str:
    tags = ticket.get("tags") or []
    return template.format(
        subject=ticket.get("subject", ""),
        status=ticket.get("status", ""),
        tags=", ".join(tags) if tags else "(none)",
        formatted_comments=formatted_comments,
    )


_RE_BEST = re.compile(r"BEST:\s*(\d+)", re.IGNORECASE)
_RE_CONFIDENCE = re.compile(r"CONFIDENCE:\s*(high|medium|low)", re.IGNORECASE)
_RE_REASON = re.compile(r"REASON:\s*(.+)", re.IGNORECASE)


def parse_llm_response(text: str) -> dict[str, Any] | None:
    """Extract BEST / CONFIDENCE / REASON from LLM output.  Returns None on failure."""
    m_best = _RE_BEST.search(text)
    m_conf = _RE_CONFIDENCE.search(text)
    m_reason = _RE_REASON.search(text)
    if not m_best:
        return None
    return {
        "comment_idx": int(m_best.group(1)),
        "confidence": m_conf.group(1).lower() if m_conf else "low",
        "reasoning": m_reason.group(1).strip() if m_reason else "",
    }


def create_llm(cfg: dict[str, Any]) -> Any:
    """Instantiate the llama-cpp-python Llama model from config."""
    provider = cfg["provider"]
    if provider != "llama_cpp":
        raise SystemExit(f"select-answers: unsupported provider '{provider}' (only 'llama_cpp' is implemented)")

    llama_cfg = cfg.get("llama_cpp", {})
    model_path = llama_cfg.get("model_path")
    if not model_path or not Path(model_path).is_file():
        raise SystemExit(
            f"select-answers: model file not found: {model_path}\n"
            "  Set llama_cpp.model_path in the config to a valid .gguf file."
        )

    from llama_cpp import Llama  # deferred so --dry-run doesn't require the dep

    return Llama(
        model_path=str(model_path),
        n_gpu_layers=llama_cfg.get("n_gpu_layers", -1),
        n_ctx=llama_cfg.get("n_ctx", 8192),
        verbose=False,
    )


def probe_llm(llm: Any, gen_cfg: dict[str, Any]) -> None:
    """
    Run a minimal completion to verify the loaded model can run inference.
    Raises RuntimeError if load path works but generation fails or returns an unusable shape.
    """
    try:
        output = llm(
            "Reply with the single word OK.\n",
            max_tokens=min(32, gen_cfg.get("max_tokens", 512)),
            temperature=0.0,
            stop=["\n\n", "\n"],
        )
    except Exception as e:
        raise RuntimeError(f"LLM inference raised an exception: {e}") from e

    choices = output.get("choices")
    if not isinstance(choices, list) or len(choices) == 0:
        raise RuntimeError(f"LLM returned no choices: {output!r}")
    first = choices[0]
    if not isinstance(first, dict) or "text" not in first:
        raise RuntimeError(f"LLM choice has unexpected shape: {first!r}")
    # text may be empty on some models; structure is enough for a smoke test


def query_llm(llm: Any, prompt: str, gen_cfg: dict[str, Any]) -> str:
    output = llm(
        prompt,
        max_tokens=gen_cfg.get("max_tokens", 512),
        temperature=gen_cfg.get("temperature", 0.1),
        stop=["\n\n"],
    )
    return output["choices"][0]["text"].strip()


# ---------------------------------------------------------------------------
# Answers file I/O (append-only JSONL, dedup by last-write-wins)
# ---------------------------------------------------------------------------

def load_existing_answers(path: Path) -> dict[int, dict[str, Any]]:
    mapping: dict[int, dict[str, Any]] = {}
    if not path.is_file():
        return mapping
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            mapping[obj["ticket_id"]] = obj
    return mapping


def append_answer(path: Path, record: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Summary generation
# ---------------------------------------------------------------------------

def write_summary(
    exp_dir: Path,
    cfg: dict[str, Any],
    total_tickets: int,
    mapped_previous: int,
    mapped_this_run: int,
    auto_selected: int,
    llm_selected: int,
    skipped_no_agent: int,
    parse_failures: int,
    confidence_counts: dict[str, int],
    *,
    limit_note: str | None = None,
) -> None:
    prompt_text = (exp_dir / "prompt.txt").read_text(encoding="utf-8")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S %Z")

    llama_cfg = cfg.get("llama_cpp", {})
    model_display = llama_cfg.get("model_path", "(unknown)")

    lines = [
        f"# Experiment: {cfg['experiment']}",
        "",
        f"**Run date**: {now}",
        f"**Model**: {model_display}",
        f"**Input**: {cfg['input']} ({total_tickets} tickets)",
        "",
    ]
    if limit_note:
        lines.append(f"**Run mode**: {limit_note}")
        lines.append("")
    lines += [
        "## Stats",
        "",
        f"- Total tickets: {total_tickets}",
        f"- Mapped (this run): {mapped_this_run}",
        f"- Mapped (previous runs): {mapped_previous}",
        f"- Auto-selected (single agent comment): {auto_selected}",
        f"- LLM-selected: {llm_selected}",
        f"- Skipped (no agent comments): {skipped_no_agent}",
        f"- Parse failures: {parse_failures}",
        "",
        "## Confidence breakdown",
        "",
        f"- High: {confidence_counts.get('high', 0)}",
        f"- Medium: {confidence_counts.get('medium', 0)}",
        f"- Low: {confidence_counts.get('low', 0)} (review recommended)",
        "",
        "## Prompt used",
        "",
        "```",
        prompt_text.rstrip(),
        "```",
        "",
    ]

    (exp_dir / "experiment_summary.md").write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def run_select_answers(
    *,
    config_path: Path,
    dry_run: bool = False,
    limit: int | None = None,
    skip_llm_probe: bool = False,
) -> int:
    cfg = load_config(config_path)

    input_path = Path(cfg["input"])
    if not input_path.is_file():
        print(f"select-answers: input not found: {input_path}", file=sys.stderr)
        return 1

    exp_dir = init_experiment(cfg, config_path)
    answers_path = exp_dir / "answers.jsonl"

    agent_ids_path = Path(cfg["agent_ids_config"])
    if not agent_ids_path.is_file():
        print(f"select-answers: agent_ids_config not found: {agent_ids_path}", file=sys.stderr)
        return 1
    agent_map = load_author_map(agent_ids_path)
    agent_ids = set(agent_map.keys())

    # Load tickets
    tickets: list[dict[str, Any]] = []
    with input_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(f"select-answers: line {line_no}: bad JSON: {e}", file=sys.stderr)
                return 1
            tickets.append(obj)

    existing = load_existing_answers(answers_path)
    prompt_template = (exp_dir / "prompt.txt").read_text(encoding="utf-8")

    unmapped = [t for t in tickets if t["ticket"]["id"] not in existing]
    unmapped_total = len(unmapped)
    limit_note: str | None = None
    if limit is not None:
        if limit < 1:
            print("select-answers: --limit must be >= 1", file=sys.stderr)
            return 1
        if len(unmapped) > limit:
            limit_note = f"Partial run: only the first {limit} unmapped ticket(s) (of {unmapped_total} unmapped)."
            unmapped = unmapped[:limit]
        else:
            limit_note = f"Limit {limit} requested; {len(unmapped)} unmapped ticket(s) to process (all fit under limit)."

    print(f"select-answers: experiment '{cfg['experiment']}'")
    print(f"  Input: {input_path} ({len(tickets)} tickets)")
    print(f"  Already mapped: {len(existing)}")
    print(f"  Unmapped (queue): {unmapped_total}")
    print(f"  To process this run: {len(unmapped)}")
    if limit is not None and limit_note:
        print(f"  {limit_note}")

    if dry_run:
        print("  --dry-run: stopping here (no LLM loaded, no tickets processed)")
        return 0

    # Load LLM only when there's work to do
    llm = None
    needs_llm = False
    for t in unmapped:
        comments = t.get("comments", [])
        requester_id = t["ticket"].get("requester_id")
        roles = classify_comments(comments, agent_ids, requester_id)
        agent_count = roles.count("Agent")
        if agent_count > 1:
            needs_llm = True
            break

    gen_cfg = cfg.get("generation", {})
    model_name = Path(cfg.get("llama_cpp", {}).get("model_path", "unknown")).stem

    if needs_llm:
        print("  Loading LLM...")
        llm = create_llm(cfg)
        if not skip_llm_probe:
            try:
                probe_llm(llm, gen_cfg)
            except RuntimeError as e:
                print(f"select-answers: LLM probe failed: {e}", file=sys.stderr)
                return 1
            print("  LLM probe OK (smoke inference completed).")
        else:
            print("  Skipping LLM probe (--skip-llm-probe).")
    else:
        print("  No multi-agent-comment tickets to process; skipping LLM load")

    stats_auto = 0
    stats_llm = 0
    stats_skipped = 0
    stats_parse_fail = 0
    mapped_this_run = 0

    for i, ticket_rec in enumerate(unmapped):
        ticket = ticket_rec["ticket"]
        tid = ticket["id"]
        comments = ticket_rec.get("comments", [])
        requester_id = ticket.get("requester_id")
        roles = classify_comments(comments, agent_ids, requester_id)

        agent_indices = [j for j, r in enumerate(roles) if r == "Agent"]

        if not agent_indices:
            print(f"  SKIP ticket {tid}: no agent comments", file=sys.stderr)
            stats_skipped += 1
            continue

        if len(agent_indices) == 1:
            idx = agent_indices[0]
            record = {
                "ticket_id": tid,
                "comment_id": comments[idx].get("id"),
                "comment_idx": idx,
                "confidence": "high",
                "source": "auto",
                "model": None,
                "reasoning": "Single agent comment — auto-selected",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            append_answer(answers_path, record)
            mapped_this_run += 1
            stats_auto += 1
            continue

        # Multiple agent comments — ask the LLM
        formatted = format_comments_for_prompt(comments, roles)
        prompt = build_prompt(prompt_template, ticket, formatted)

        raw_response = query_llm(llm, prompt, gen_cfg)
        parsed = parse_llm_response(raw_response)

        if parsed is None or parsed["comment_idx"] not in range(len(comments)):
            print(
                f"  PARSE FAIL ticket {tid}: could not extract valid answer from LLM output:\n"
                f"    {raw_response!r}",
                file=sys.stderr,
            )
            stats_parse_fail += 1
            continue

        chosen_idx = parsed["comment_idx"]
        if roles[chosen_idx] != "Agent":
            print(
                f"  WARN ticket {tid}: LLM chose comment {chosen_idx} which is {roles[chosen_idx]}, "
                f"not Agent. Falling back to first agent comment.",
                file=sys.stderr,
            )
            chosen_idx = agent_indices[0]
            parsed["confidence"] = "low"
            parsed["reasoning"] = (
                f"LLM chose non-agent comment {parsed['comment_idx']}; "
                f"fell back to first agent comment {chosen_idx}"
            )

        record = {
            "ticket_id": tid,
            "comment_id": comments[chosen_idx].get("id"),
            "comment_idx": chosen_idx,
            "confidence": parsed["confidence"],
            "source": "llm",
            "model": model_name,
            "reasoning": parsed["reasoning"],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        append_answer(answers_path, record)
        mapped_this_run += 1
        stats_llm += 1

        if (i + 1) % 50 == 0:
            print(f"  Processed {i + 1}/{len(unmapped)} unmapped tickets...")

    # Confidence breakdown from the full answers file (including previous runs)
    all_answers = load_existing_answers(answers_path)
    confidence_counts: dict[str, int] = {"high": 0, "medium": 0, "low": 0}
    for ans in all_answers.values():
        level = ans.get("confidence", "low")
        confidence_counts[level] = confidence_counts.get(level, 0) + 1

    write_summary(
        exp_dir=exp_dir,
        cfg=cfg,
        total_tickets=len(tickets),
        mapped_previous=len(existing),
        mapped_this_run=mapped_this_run,
        auto_selected=stats_auto,
        llm_selected=stats_llm,
        skipped_no_agent=stats_skipped,
        parse_failures=stats_parse_fail,
        confidence_counts=confidence_counts,
        limit_note=limit_note,
    )

    print(
        f"\nselect-answers: done. "
        f"mapped={mapped_this_run} (auto={stats_auto}, llm={stats_llm}), "
        f"skipped={stats_skipped}, parse_failures={stats_parse_fail}"
    )
    print(f"  Answers:  {answers_path}")
    print(f"  Summary:  {exp_dir / 'experiment_summary.md'}")

    return 0
