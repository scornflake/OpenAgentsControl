#!/usr/bin/env python3
"""
Download GGUF weights from a Hugging Face model repo into models/<repo-name>/.

Supports pasting a browser URL, validates that the repo contains .gguf files,
and optionally merges split shards with gguf-split (from llama.cpp) when on PATH.

Authentication: ``HF_TOKEN`` in the repo root ``.env`` (loaded automatically),
environment variable, or ``huggingface-cli login``.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path
from typing import Sequence

# Server root: server/training/download_hf_gguf.py -> parents[1]
REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_model_ref(raw: str) -> str:
    """
    Return Hugging Face model repo id ``org/name`` from a URL or bare ``org/name``.
    """
    s = raw.strip().strip('"').strip("'")
    if not s:
        raise ValueError("empty model reference")

    # Bare org/repo (no URL)
    if "huggingface.co" not in s and "hf.co" not in s:
        if re.fullmatch(r"[\w.-]+/[\w.-]+", s):
            return s
        raise ValueError(
            f"not a valid org/repo: {raw!r}\n"
            "  Expected something like Qwen/Qwen2.5-7B-Instruct-GGUF or a huggingface.co URL."
        )

    # Reject wrong repo types in URL path
    if re.search(r"huggingface\.co/(?:datasets|spaces)/", s) or re.search(
        r"hf\.co/(?:datasets|spaces)/", s
    ):
        raise ValueError(
            "URL points to datasets or spaces; this script only supports model repos with .gguf files."
        )

    # https://huggingface.co/org/repo/...
    # https://huggingface.co/org/repo/tree/main
    m = re.search(
        r"(?:huggingface\.co|hf\.co)/([^/\s?#]+)/([^/\s?#]+)",
        s,
    )
    if not m:
        raise ValueError(f"could not parse org/repo from URL: {raw!r}")

    org, name = m.group(1), m.group(2)
    if org in ("datasets", "spaces", "orgs", "collections"):
        raise ValueError(f"unsupported Hugging Face path segment: {org!r}")

    return f"{org}/{name}"


def list_gguf_paths(files: Sequence[str]) -> list[str]:
    return sorted(f for f in files if f.endswith(".gguf"))


def filter_includes(gguf_paths: Sequence[str], include_patterns: Sequence[str]) -> list[str]:
    if not include_patterns:
        return list(gguf_paths)
    out: list[str] = []
    for f in gguf_paths:
        base = Path(f).name
        for pat in include_patterns:
            if fnmatch(f, pat) or fnmatch(base, pat):
                out.append(f)
                break
    return sorted(set(out))


def main() -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv(REPO_ROOT / ".env")
    except ImportError:
        pass

    parser = argparse.ArgumentParser(
        description="Download .gguf files from a Hugging Face model repo into models/<name>/.",
        epilog=(
            "Merge (optional): if shards like *-00001-of-*.gguf are present and --merge is set, "
            "runs: gguf-split --merge <first-shard> <output.gguf> when gguf-split is on PATH. "
            "Otherwise llama-cpp-python can load the first shard directly (siblings in the same folder)."
        ),
    )
    parser.add_argument(
        "model_ref",
        help="Hugging Face model URL (paste from browser) or org/repo id",
    )
    parser.add_argument(
        "--include",
        action="append",
        default=[],
        metavar="PATTERN",
        help=(
            "Glob for files to download (repeatable), e.g. --include \"*q5_k_m*.gguf\". "
            "Default: all .gguf files in the repo."
        ),
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (default: models/<repo-name> under project root)",
    )
    parser.add_argument(
        "--revision",
        default=None,
        help="Git revision (branch, tag, or commit) — default: repo default branch",
    )
    parser.add_argument(
        "--merge",
        action="store_true",
        help="After download, merge split GGUF shards with gguf-split if available on PATH",
    )
    args = parser.parse_args()

    try:
        repo_id = parse_model_ref(args.model_ref)
    except ValueError as e:
        print(f"download-hf-gguf: {e}", file=sys.stderr)
        return 1

    try:
        from huggingface_hub import HfApi, snapshot_download
    except ImportError:
        print(
            "download-hf-gguf: huggingface_hub is required. Install with: pip install huggingface_hub",
            file=sys.stderr,
        )
        return 1

    api = HfApi()

    try:
        files = api.list_repo_files(repo_id, repo_type="model", revision=args.revision)
    except Exception as e:
        print(f"download-hf-gguf: failed to list repo {repo_id!r}: {e}", file=sys.stderr)
        return 1

    gguf_all = list_gguf_paths(files)
    gguf_matched = filter_includes(gguf_all, args.include)

    if not gguf_all:
        print(
            f"download-hf-gguf: no .gguf files in model repo {repo_id!r}.\n"
            "  This may not be a GGUF collection, or files use a different layout.",
            file=sys.stderr,
        )
        return 1

    if not gguf_matched:
        print(
            f"download-hf-gguf: no .gguf files match --include patterns in {repo_id!r}.\n"
            f"  Available: {len(gguf_all)} file(s), e.g. {gguf_all[:5]!r}{'...' if len(gguf_all) > 5 else ''}",
            file=sys.stderr,
        )
        return 1

    repo_name = repo_id.split("/")[-1]
    local_dir = args.out_dir if args.out_dir is not None else REPO_ROOT / "models" / repo_name
    local_dir = local_dir.resolve()
    local_dir.mkdir(parents=True, exist_ok=True)

    allow_patterns = list(args.include) if args.include else ["*.gguf", "**/*.gguf"]

    print(f"download-hf-gguf: repo {repo_id}")
    print(f"  Downloading {len(gguf_matched)} matching .gguf file(s) -> {local_dir}")

    try:
        snapshot_download(
            repo_id=repo_id,
            repo_type="model",
            revision=args.revision,
            local_dir=str(local_dir),
            local_dir_use_symlinks=False,
            allow_patterns=allow_patterns,
        )
    except Exception as e:
        print(f"download-hf-gguf: snapshot_download failed: {e}", file=sys.stderr)
        return 1

    downloaded_gguf = sorted(local_dir.rglob("*.gguf"))
    if not downloaded_gguf:
        print(
            f"download-hf-gguf: no .gguf files found under {local_dir} after download.",
            file=sys.stderr,
        )
        return 1

    print("  Downloaded:")
    for p in downloaded_gguf:
        print(f"    {p}")

    # Hint for config: prefer single file, else first shard
    if len(downloaded_gguf) == 1:
        suggested = downloaded_gguf[0]
    else:
        # Prefer a *-00001-of-* shard if present (llama-cpp loads first shard)
        shards = sorted(local_dir.rglob("*-00001-of-*.gguf"))
        suggested = shards[0] if shards else downloaded_gguf[0]

    rel = suggested.relative_to(REPO_ROOT)
    print()
    print(f"  Suggested llama_cpp.model_path (relative to repo root):")
    print(f"    {rel.as_posix()}")

    if args.merge:
        first_shards = sorted(local_dir.rglob("*-00001-of-*.gguf"))
        if not first_shards:
            print()
            print("  --merge: no split shards (*-00001-of-*.gguf) found; nothing to merge.")
        else:
            if len(first_shards) > 1:
                print()
                print(
                    f"  --merge: multiple shard sets ({len(first_shards)}); merging only the first:",
                    first_shards[0],
                )
            exe = shutil.which("gguf-split")
            if not exe:
                print()
                print(
                    "  --merge: gguf-split not found on PATH (build from llama.cpp). "
                    "You can still use llama-cpp-python with the first shard path above."
                )
            else:
                fs = first_shards[0]
                # Output: <stem-before-00001-of>-merged.gguf
                stem = fs.stem
                if "-00001-of-" in stem:
                    prefix = stem.split("-00001-of-", 1)[0]
                else:
                    prefix = stem
                out_gguf = local_dir / f"{prefix}-merged.gguf"
                print()
                print(f"  Merging with: {exe}")
                print(f"    {fs.name} -> {out_gguf.name}")
                try:
                    subprocess.run(
                        [exe, "--merge", str(fs), str(out_gguf)],
                        check=True,
                    )
                    rel_m = out_gguf.relative_to(REPO_ROOT)
                    print()
                    print(f"  Merged file; suggested model_path:")
                    print(f"    {rel_m.as_posix()}")
                except subprocess.CalledProcessError as e:
                    print(f"download-hf-gguf: gguf-split failed: {e}", file=sys.stderr)
                    return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
