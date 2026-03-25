"""LLM-as-judge: compare gold vs generated replies using an OpenAI-compatible Chat Completions API."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

JUDGE_PROMPT = """\
You are an expert support quality evaluator.
Given the ticket and two replies (A = gold human reply, B = model generated), score:

Relevance & correctness     (0-10)
Empathy & tone              (0-10)
Conciseness & clarity       (0-10)
Resolution effectiveness    (0-10)

Then say WINNER: A, B or TIE

Ticket:
{ticket}

Reply A (gold):
{gold}

Reply B (model):
{generated}

Scores + winner:"""


_WINNER_RE = re.compile(r"WINNER:\s*([ABTIE][^\\n]*)", re.IGNORECASE)


def parse_judgment_raw(raw: str) -> dict[str, Any]:
    """Best-effort structured fields from judge free text (winner line is most reliable)."""
    out: dict[str, Any] = {}
    wm = _WINNER_RE.search(raw)
    if wm:
        w = wm.group(1).strip().upper()
        if w.startswith("A"):
            out["winner"] = "A"
        elif w.startswith("B"):
            out["winner"] = "B"
        else:
            out["winner"] = "TIE"
    return out


def score_with_judge(client: Any, model: str, ticket: str, gold: str, generated: str) -> str:
    prompt = JUDGE_PROMPT.format(ticket=ticket, gold=gold, generated=generated)
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        temperature=0.1,
    )
    content = resp.choices[0].message.content
    return (content or "").strip()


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
        "--parse-scores",
        action="store_true",
        help="Add judgment_parsed object with best-effort numeric scores and winner",
    )
    args = parser.parse_args()

    if not args.api_key:
        raise SystemExit("Set OPENAI_API_KEY or pass --api-key")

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

    from openai import OpenAI

    client = OpenAI(base_url=args.base_url, api_key=args.api_key)

    results = []

    for file in gen_dir.glob("*.json"):
        model_name = file.stem
        with open(file, encoding="utf-8") as f:
            data = json.load(f)

        for item in data:
            judgment = score_with_judge(
                client,
                args.judge_model,
                item["ticket"],
                item["gold"],
                item["generated"],
            )
            row: dict[str, Any] = {
                "model": model_name,
                "example_id": item["id"],
                "judgment_raw": judgment,
            }
            if args.parse_scores:
                row["judgment_parsed"] = parse_judgment_raw(judgment)
            results.append(row)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Judgments saved → {out_path}")


if __name__ == "__main__":
    main()
