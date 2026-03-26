"""LLM-as-judge with strict JSON v2 output."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import time
from pathlib import Path
from typing import Any

JUDGMENT_SCHEMA_VERSION = 2
VALID_WINNERS = {"A", "B", "TIE"}
SCORE_KEYS = (
    "relevance_correctness",
    "empathy_tone",
    "conciseness_clarity",
    "resolution_effectiveness",
)

JUDGE_PROMPT = """\
You are an expert support quality evaluator.
Given the ticket and two replies (A = gold human reply, B = model generated), score:

Relevance & correctness (0-10)
Empathy & tone (0-10)
Conciseness & clarity (0-10)
Resolution effectiveness (0-10)

Return ONLY valid JSON (no markdown, no prose) with exactly this shape:
{{
  "winner": "A|B|TIE",
  "scores": {{
    "relevance_correctness": <number 0-10>,
    "empathy_tone": <number 0-10>,
    "conciseness_clarity": <number 0-10>,
    "resolution_effectiveness": <number 0-10>
  }},
  "rationale": "<short explanation>"
}}

Ticket:
{ticket}

Reply A (gold):
{gold}

Reply B (model):
{generated}
"""


def parse_judgment_json(raw: str) -> dict[str, Any]:
    """Parse and validate strict judge JSON payload; raise ValueError on any violation."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"invalid JSON from judge: {e}") from e
    if not isinstance(data, dict):
        raise ValueError("judge output must be a JSON object")

    winner = data.get("winner")
    if not isinstance(winner, str):
        raise ValueError("winner must be a string")
    winner_up = winner.strip().upper()
    if winner_up not in VALID_WINNERS:
        raise ValueError(f"winner must be one of {sorted(VALID_WINNERS)}")

    scores = data.get("scores")
    if not isinstance(scores, dict):
        raise ValueError("scores must be an object")
    clean_scores: dict[str, float] = {}
    for key in SCORE_KEYS:
        v = scores.get(key)
        if not isinstance(v, (int, float)):
            raise ValueError(f"scores.{key} must be a number")
        fv = float(v)
        if fv < 0.0 or fv > 10.0:
            raise ValueError(f"scores.{key} must be in [0, 10]")
        clean_scores[key] = fv

    rationale = data.get("rationale")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("rationale must be a non-empty string")

    return {
        "winner": winner_up,
        "scores": clean_scores,
        "rationale": rationale.strip(),
    }


def score_with_judge(
    client: Any,
    model: str,
    ticket: str,
    gold: str,
    generated: str,
    *,
    prompt_template: str = JUDGE_PROMPT,
    max_tokens: int = 300,
    temperature: float = 0.0,
) -> str:
    prompt = prompt_template.format(ticket=ticket, gold=gold, generated=generated)
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=temperature,
    )
    content = resp.choices[0].message.content
    return (content or "").strip()


def run_judge(
    *,
    gen_dir: Path,
    out_path: Path,
    base_url: str,
    api_key: str,
    judge_model: str,
    prompt_template: str = JUDGE_PROMPT,
    max_tokens: int = 300,
    temperature: float = 0.0,
    progress_label: str = "judge",
    progress_every: int = 25,
    parallel: int = 1,
) -> Path:
    if not api_key:
        raise SystemExit("Set OPENAI_API_KEY or pass --api-key")

    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key)
    if parallel < 1:
        raise SystemExit(f"judge: --parallel must be >= 1 (got {parallel})")
    results = []
    started = time.monotonic()

    def _fmt_elapsed() -> str:
        secs = int(max(0.0, time.monotonic() - started))
        mm, ss = divmod(secs, 60)
        hh, mm = divmod(mm, 60)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    for file in gen_dir.glob("*.json"):
        model_name = file.stem
        with file.open(encoding="utf-8") as f:
            data = json.load(f)

        total = len(data) if isinstance(data, list) else 0

        def _judge_one(idx: int, item: dict[str, Any]) -> tuple[int, dict[str, Any]]:
            current = idx + 1
            judgment = score_with_judge(
                client,
                judge_model,
                item["ticket"],
                item["gold"],
                item["generated"],
                prompt_template=prompt_template,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            parsed = parse_judgment_json(judgment)
            row: dict[str, Any] = {
                "schema_version": JUDGMENT_SCHEMA_VERSION,
                "model": model_name,
                "example_id": item["id"],
                "winner": parsed["winner"],
                "scores": parsed["scores"],
                "rationale": parsed["rationale"],
            }
            if current == 1 or current == total or (progress_every > 0 and current % progress_every == 0):
                print(f"{progress_label} {current}/{total} ({_fmt_elapsed()})")
            return idx, row

        rows_by_idx: dict[int, dict[str, Any]] = {}
        if parallel == 1:
            for idx, item in enumerate(data):
                row_idx, row = _judge_one(idx, item)
                rows_by_idx[row_idx] = row
        else:
            with ThreadPoolExecutor(max_workers=parallel) as executor:
                futures = [executor.submit(_judge_one, idx, item) for idx, item in enumerate(data)]
                for fut in as_completed(futures):
                    row_idx, row = fut.result()
                    rows_by_idx[row_idx] = row
        results.extend(rows_by_idx[i] for i in sorted(rows_by_idx.keys()))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Judgments saved → {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        help="OpenAI-compatible API base URL",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("OPENAI_API_KEY", ""),
        help="API key (default: OPENAI_API_KEY)",
    )
    parser.add_argument("--judge-model", required=True, help="Judge model id on the server")
    parser.add_argument(
        "--experiment-dir",
        default=None,
        type=str,
        help="data/experiments/<exp>: reads artifacts/generations/, writes artifacts/eval_results.jsonl",
    )
    parser.add_argument(
        "--generations-dir",
        default=None,
        type=str,
        help="With --output when not using --experiment-dir",
    )
    parser.add_argument(
        "--output",
        default=None,
        type=str,
        help="With --generations-dir when not using --experiment-dir",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=300,
        help="Max judge output tokens (default: 300)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Judge sampling temperature (default: 0.0 for deterministic eval)",
    )
    parser.add_argument(
        "--parallel",
        type=int,
        default=1,
        help="Max in-flight requests (default: 1)",
    )
    args = parser.parse_args()

    if args.experiment_dir:
        exp = Path(args.experiment_dir)
        gen_dir = exp / "artifacts" / "generations"
        out_path = exp / "artifacts" / "eval_results.jsonl"
    elif args.generations_dir and args.output:
        gen_dir = Path(args.generations_dir)
        out_path = Path(args.output)
    else:
        raise SystemExit(
            "judge: pass --experiment-dir data/experiments/<exp>, or both --generations-dir and --output"
        )

    run_judge(
        gen_dir=gen_dir,
        out_path=out_path,
        base_url=args.base_url,
        api_key=args.api_key,
        judge_model=args.judge_model,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        parallel=args.parallel,
    )


if __name__ == "__main__":
    main()
