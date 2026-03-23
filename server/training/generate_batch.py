# training/generate_batch.py
import argparse
import json
from pathlib import Path
from typing import List, Dict

from llama_cpp import Llama

def generate_reply(llm: Llama, messages: List[Dict]) -> str:
    # Simple chat completion
    output = llm.create_chat_completion(messages, max_tokens=1024, temperature=0.7)
    return output["choices"][0]["message"]["content"].strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", default="data/test_set_100.jsonl", type=str)
    parser.add_argument("--models", nargs="+", required=True, help="paths to .gguf files")
    parser.add_argument("--output-dir", default="experiments/generations", type=str)
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    test_data = []
    with open(args.test) as f:
        for line in f:
            test_data.append(json.loads(line))

    for gguf_path in args.models:
        model_name = Path(gguf_path).stem
        print(f"Generating with {model_name} ...")

        llm = Llama(model_path=gguf_path, n_gpu_layers=-1, n_ctx=8192, verbose=False)

        results = []
        for i, example in enumerate(test_data):
            reply = generate_reply(llm, example["messages"][:-1])  # exclude gold assistant
            results.append({
                "id": i,
                "ticket": example["messages"][1]["content"],  # user prompt
                "gold": example["messages"][-1]["content"],
                "generated": reply
            })

        out_file = out_dir / f"{model_name}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print(f"Saved: {out_file}")

if __name__ == "__main__":
    main()