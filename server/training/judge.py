# training/judge.py
import argparse
import json
from pathlib import Path

from llama_cpp import Llama

JUDGE_PROMPT = """\
You are an expert support quality evaluator.
Given the ticket and two replies (A = gold human reply, B = model generated), score:

Relevance & correctness     (0-10)
Empathy & tone              (0-10)
Conciseness & clarity       (0-10)
Resolution effectiveness    (0-10)

Then say WINNER: A, B or TIE

Ticket:
{ ticket }

Reply A (gold):
{ gold }

Reply B (model):
{ generated }

Scores + winner:"""

def score_with_judge(llm, ticket, gold, generated):
    prompt = JUDGE_PROMPT.format(ticket=ticket, gold=gold, generated=generated)
    output = llm(prompt, max_tokens=300, temperature=0.1, stop=["\n\n"])
    return output["choices"][0]["text"].strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--judge-gguf", required=True, help="path to strong judge model .gguf")
    parser.add_argument("--generations-dir", default="experiments/generations", type=str)
    parser.add_argument("--output", default="experiments/eval_results.jsonl", type=str)
    args = parser.parse_args()

    judge = Llama(args.judge_gguf, n_gpu_layers=-1, n_ctx=8192, verbose=False)

    results = []
    gen_dir = Path(args.generations_dir)

    for file in gen_dir.glob("*.json"):
        model_name = file.stem
        with open(file) as f:
            data = json.load(f)

        for item in data:
            judgment = score_with_judge(judge, item["ticket"], item["gold"], item["generated"])
            results.append({
                "model": model_name,
                "example_id": item["id"],
                "judgment_raw": judgment,
            })

    with open(args.output, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Judgments saved → {args.output}")

if __name__ == "__main__":
    main()