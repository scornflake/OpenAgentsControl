"""Batch-generate replies on a JSONL using an OpenAI-compatible Chat Completions API."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


def generate_reply(client: Any, model: str, messages: list[dict[str, Any]]) -> str:
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=1024,
        temperature=0.7,
    )
    choice = resp.choices[0].message
    content = choice.content
    return (content or "").strip()


def eval_ticket_text(example: dict[str, Any]) -> str:
    """Human-readable context for judging: prefer ticket_prompt, else all non-system pre-assistant content."""
    if "ticket_prompt" in example and isinstance(example["ticket_prompt"], str) and example["ticket_prompt"].strip():
        return example["ticket_prompt"].strip()
    msgs = example.get("messages")
    if not isinstance(msgs, list):
        return ""
    parts: list[str] = []
    for m in msgs:
        if not isinstance(m, dict):
            continue
        if m.get("role") == "assistant":
            break
        if m.get("role") == "system":
            continue
        c = m.get("content")
        if isinstance(c, str) and c.strip():
            parts.append(c.strip())
    return "\n\n".join(parts)


def gold_text(example: dict[str, Any]) -> str:
    msgs = example.get("messages")
    if not isinstance(msgs, list):
        return ""
    for i in range(len(msgs) - 1, -1, -1):
        m = msgs[i]
        if isinstance(m, dict) and m.get("role") == "assistant":
            c = m.get("content")
            return (c or "").strip() if isinstance(c, str) else ""
    return ""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate assistant replies for each example via Chat Completions API.",
    )
    parser.add_argument(
        "--test",
        required=True,
        type=str,
        help="Messages JSONL for eval (e.g. data/experiments/<exp>/sft/test.jsonl)",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        help="OpenAI-compatible API base URL (default: OPENAI_BASE_URL or https://api.openai.com/v1)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("OPENAI_API_KEY", ""),
        help="API key (default: OPENAI_API_KEY)",
    )
    parser.add_argument("--model", required=True, help="Model id on the server")
    parser.add_argument(
        "--output-dir",
        default=None,
        type=str,
        help="Default: data/experiments/<exp>/artifacts/generations when --test is .../sft/test.jsonl",
    )
    args = parser.parse_args()

    if not args.api_key:
        raise SystemExit("Set OPENAI_API_KEY or pass --api-key")

    from openai import OpenAI

    client = OpenAI(base_url=args.base_url, api_key=args.api_key)

    test_path = Path(args.test).resolve()
    if args.output_dir:
        out_dir = Path(args.output_dir)
    elif test_path.name == "test.jsonl" and test_path.parent.name == "sft":
        out_dir = test_path.parent.parent / "artifacts" / "generations"
    else:
        raise SystemExit(
            "generate-batch: pass --output-dir, or use --test at "
            "data/experiments/<exp>/sft/test.jsonl so output defaults to "
            "<exp>/artifacts/generations/"
        )
    out_dir.mkdir(parents=True, exist_ok=True)

    test_data: list[dict[str, Any]] = []
    with open(args.test, encoding="utf-8") as f:
        for line in f:
            test_data.append(json.loads(line))

    print(f"Generating with {args.model} ...")

    results = []
    for i, example in enumerate(test_data):
        msgs = example.get("messages")
        if not isinstance(msgs, list) or not msgs:
            continue
        if isinstance(msgs[-1], dict) and msgs[-1].get("role") == "assistant":
            prompt_messages = msgs[:-1]
        else:
            prompt_messages = msgs
        prompt_messages = [m for m in prompt_messages if isinstance(m, dict)]
        if not prompt_messages:
            continue
        reply = generate_reply(client, args.model, prompt_messages)
        ticket = eval_ticket_text(example)
        gold = gold_text(example)
        results.append(
            {
                "id": i,
                "ticket": ticket,
                "gold": gold,
                "generated": reply,
            }
        )

    safe_name = args.model.replace("/", "-").replace(":", "-")
    out_file = out_dir / f"{safe_name}.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"Saved: {out_file}")


if __name__ == "__main__":
    main()
