"""Batch-generate replies on a test JSONL using an OpenAI-compatible Chat Completions API."""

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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate assistant replies for each test example via Chat Completions API.",
    )
    parser.add_argument("--test", default="data/test_set_100.jsonl", type=str)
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
    parser.add_argument("--output-dir", default="experiments/generations", type=str)
    args = parser.parse_args()

    if not args.api_key:
        raise SystemExit("Set OPENAI_API_KEY or pass --api-key")

    from openai import OpenAI

    client = OpenAI(base_url=args.base_url, api_key=args.api_key)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    test_data: list[dict[str, Any]] = []
    with open(args.test, encoding="utf-8") as f:
        for line in f:
            test_data.append(json.loads(line))

    print(f"Generating with {args.model} ...")

    results = []
    for i, example in enumerate(test_data):
        reply = generate_reply(client, args.model, example["messages"][:-1])
        results.append(
            {
                "id": i,
                "ticket": example["messages"][1]["content"],
                "gold": example["messages"][-1]["content"],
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
