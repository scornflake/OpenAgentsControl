"""Interactive chat with a model under ``data/experiments/<exp>/artifacts/``.

Uses experiment ``training_config.yaml`` approach (A/B/C/D) and ``sft/export_manifest.json``
for system prompt provenance.

CLI: ``python -m training.train chat --experiment <name>``
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml

from training.train.experiment_config import ExperimentPromptConfig, load_experiment_prompt_config


def _here() -> Path:
    return Path(__file__).resolve().parents[2]


def resolve_artifacts_dir(experiment: str) -> Path:
    """Return ``.../data/experiments/<exp>/artifacts`` (or an explicit artifacts path)."""
    here = _here()
    raw = Path(experiment)
    if not raw.is_absolute():
        raw = (here / experiment).resolve()
    else:
        raw = raw.resolve()

    if raw.name == "artifacts" and raw.is_dir():
        return raw
    if (raw / "artifacts").is_dir():
        return raw / "artifacts"
    if (raw / "merged-hf" / "config.json").is_file() or (raw / "hf-sharded" / "config.json").is_file():
        return raw
    if "/" not in experiment.replace("\\", "/") and not experiment.startswith("data/"):
        cand = here / "data" / "experiments" / experiment / "artifacts"
        if cand.is_dir():
            return cand
    raise SystemExit(
        f"chat: no artifacts directory found for {experiment!r}. "
        "Use an experiment name (e.g. baseline-qwen35-s) or a path to data/experiments/<exp>/artifacts"
    )


def resolve_experiment_dir(artifacts: Path) -> Path:
    """Parent of ``artifacts/`` (``data/experiments/<name>/``)."""
    if artifacts.name == "artifacts":
        return artifacts.parent
    return artifacts


def load_training_context(experiment_dir: Path) -> tuple[dict[str, Any], ExperimentPromptConfig]:
    here = _here()
    prompt_cfg = load_experiment_prompt_config(experiment_dir, here=here, label="chat")

    p = prompt_cfg.dataset_dir / "sft" / "export_manifest.json"
    if not p.is_file():
        try:
            show = experiment_dir.relative_to(here)
        except ValueError:
            show = experiment_dir
        raise SystemExit(f"chat: missing {p}. Run stage 5: ./5-export-sft.zsh {prompt_cfg.dataset_dir}")
    data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"chat: invalid manifest (not an object): {p}")
    return data, prompt_cfg


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_sft_config_yaml(here: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    rel = manifest.get("sft_config")
    if not isinstance(rel, str) or not rel.strip():
        raise SystemExit("chat: manifest missing sft_config path")
    path = (here / rel).resolve() if not Path(rel).is_absolute() else Path(rel).resolve()
    if not path.is_file():
        raise SystemExit(f"chat: sft config not found: {path}")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise SystemExit(f"chat: {path} root must be a mapping")
    return doc


def load_system_prompt(here: Path, manifest: dict[str, Any]) -> str:
    """Load system prompt text; verify ``system_prompt_sha256`` when present."""
    rel = manifest.get("system_prompt_file")
    cfg: dict[str, Any] = {}
    if isinstance(rel, str) and rel.strip():
        path = (here / rel).resolve() if not Path(rel).is_absolute() else Path(rel).resolve()
        if not path.is_file():
            raise SystemExit(f"chat: system prompt file not found: {path}")
        raw_bytes = path.read_bytes()
        text = raw_bytes.decode("utf-8").strip()
        expected = manifest.get("system_prompt_sha256")
        if isinstance(expected, str) and len(expected) == 64:
            got = _sha256_bytes(raw_bytes)
            if got != expected:
                raise SystemExit(
                    f"chat: system prompt SHA256 mismatch (file changed since export). "
                    f"expected {expected[:16]}… got {got[:16]}… — re-run stage 5 or fix {path}"
                )
        return text

    cfg = _load_sft_config_yaml(here, manifest)
    sp_rel = cfg.get("system_prompt_file")
    if isinstance(sp_rel, str) and sp_rel.strip():
        path = (here / sp_rel).resolve() if not Path(sp_rel).is_absolute() else Path(sp_rel).resolve()
        if not path.is_file():
            raise SystemExit(f"chat: system prompt file not found: {path}")
        return path.read_text(encoding="utf-8").strip()
    raw = cfg.get("system_prompt")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    raise SystemExit("chat: could not resolve system prompt from manifest or sft_config")


def pick_inference_target(artifacts: Path) -> tuple[Path, str]:
    merged = artifacts / "merged-hf"
    if (merged / "config.json").is_file():
        return merged, "hf"
    hs = artifacts / "hf-sharded"
    if (hs / "config.json").is_file():
        return hs, "hf"
    gguf_dir = artifacts / "gguf"
    if gguf_dir.is_dir():
        ggufs = sorted(gguf_dir.glob("*.gguf"))
        if ggufs:
            return ggufs[0], "gguf"
    raise SystemExit(
        f"chat: under {artifacts} expected one of: merged-hf/, hf-sharded/ (config.json), or gguf/*.gguf"
    )


def _run_gguf_chat(gguf_path: Path, extra_llama_args: list[str]) -> None:
    print(
        "chat: GGUF mode does not apply export_manifest system/user templates; "
        "use merged-hf or hf-sharded for prompts aligned with training.",
        file=sys.stderr,
    )
    for bin_name in ("llama-cli", "llama-cpp-cli"):
        llama = shutil.which(bin_name)
        if llama:
            argv = [llama, "-m", str(gguf_path), "-cnv"] + extra_llama_args
            print(f"chat: exec {bin_name} (quit with Ctrl+C or the tool’s exit command)", file=sys.stderr)
            os.execvp(llama, argv)
    raise SystemExit(
        "chat: found a .gguf file but no llama-cli on PATH. "
        "Install llama.cpp and ensure `llama-cli` is available, or chat from merged-hf/hf-sharded via this script."
    )


_END_MARKER = "###END###"

# Qwen3.x merged chat_template.jinja splits assistant content on these literal tags.
_THINK_TAG_OPEN = "\u003cthink\u003e"
_THINK_TAG_CLOSE = "\u003c/think\u003e"
_THINK_BLOCK_RE = re.compile(
    re.escape(_THINK_TAG_OPEN) + r"[\s\S]*?" + re.escape(_THINK_TAG_CLOSE),
    re.DOTALL,
)


def _append_chat_system_extra(base: str, extra: str) -> str:
    e = extra.strip()
    if not e:
        return base
    return f"{base.rstrip()}\n\n{e}"


def _strip_thinking_blocks(text: str) -> str:
    """Remove well-formed <think>…</think> spans only.

    Unmatched leading <think> with no closing tag leaves the remainder unchanged.
    Repeat until stable so multiple disjoint blocks are removed.
    """
    prev = None
    out = text
    while prev != out:
        prev = out
        out = _THINK_BLOCK_RE.sub("", out)
    return out.strip()


def _maybe_strip_thinking_for_display(text: str, *, enable_thinking: bool) -> str:
    if enable_thinking:
        return text
    return _strip_thinking_blocks(text)


def _read_multiline_input(end_marker: str = _END_MARKER) -> str:
    print(f"(Finish with a line containing only {end_marker!r})", file=sys.stderr)
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == end_marker:
            break
        lines.append(line)
    return "\n".join(lines).strip()


def _run_hf_chat(
    model_dir: Path,
    *,
    max_new_tokens: int,
    temperature: float,
    enable_thinking: bool,
    chat_system_message_extra: str,
    here: Path,
    manifest: dict[str, Any],
    approach: str,
    debug_prompt: bool,
    subject: str,
    summary_one_shot: str | None,
    user_file: Path | None,
    stdin_user: bool,
) -> None:
    import torch
    from transformers import AutoModelForCausalLM

    from training.prompts.ticket_user_prompt import (
        format_approach_b,
        messages_for_inference,
        ticket_stub,
    )
    from training.train.chat_template_compat import apply_chat_template_with_thinking

    system_text = _append_chat_system_extra(load_system_prompt(here, manifest), chat_system_message_extra)

    print(f"chat: loading {model_dir} …", file=sys.stderr)
    tok = _load_tokenizer_compat(model_dir)
    try:
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            load_in_4bit=True,
            device_map="auto",
            trust_remote_code=True,
        )
    except Exception as e:
        print(f"chat: 4-bit load failed ({e}); trying bfloat16 without quantisation …", file=sys.stderr)
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )

    if getattr(tok, "pad_token", None) is None:
        tok.pad_token = tok.eos_token

    one_shot = (user_file is not None) or stdin_user or (summary_one_shot is not None)

    if approach == "A" and not one_shot:
        print(
            "chat: Approach A — paste the full training-style user message (as in train.jsonl "
            f"`messages[1].content`). {_END_MARKER} on its own line to finish.",
            file=sys.stderr,
        )
    elif approach == "B" and not one_shot:
        print(
            "chat: Approach B — enter Problem summary text; "
            f"{_END_MARKER} on its own line. Subject from --subject for this session.",
            file=sys.stderr,
        )
    elif approach == "C" and not one_shot:
        print(
            "chat: Approach C — paste JSON with keys ticket and prior_comments "
            f"(generic SFT shape). For plain-text input use the web UI (--web). "
            f"{_END_MARKER} on its own line to finish.",
            file=sys.stderr,
        )
    elif approach == "D" and not one_shot:
        print(
            "chat: Approach D — enter Problem summary text; "
            f"{_END_MARKER} on its own line. Subject from --subject for this session.",
            file=sys.stderr,
        )

    while True:
        if approach == "A":
            if user_file is not None:
                user_text = user_file.read_text(encoding="utf-8").strip()
            elif stdin_user:
                user_text = sys.stdin.read().strip()
                if not user_text:
                    print("chat: empty stdin", file=sys.stderr)
                    break
            else:
                try:
                    user_text = _read_multiline_input()
                except (EOFError, KeyboardInterrupt):
                    print(file=sys.stderr)
                    break
                if not user_text:
                    continue
        elif approach == "B":
            if summary_one_shot is not None:
                user_text = format_approach_b(ticket_stub(subject=subject), summary_one_shot)
            else:
                try:
                    summary = _read_multiline_input()
                except (EOFError, KeyboardInterrupt):
                    print(file=sys.stderr)
                    break
                if not summary:
                    continue
                user_text = format_approach_b(ticket_stub(subject=subject), summary)
        elif approach == "C":
            if user_file is not None:
                raw_json = user_file.read_text(encoding="utf-8").strip()
            elif stdin_user:
                raw_json = sys.stdin.read().strip()
                if not raw_json:
                    print("chat: empty stdin", file=sys.stderr)
                    break
            else:
                try:
                    raw_json = _read_multiline_input()
                except (EOFError, KeyboardInterrupt):
                    print(file=sys.stderr)
                    break
                if not raw_json:
                    continue
            try:
                obj = json.loads(raw_json)
            except json.JSONDecodeError as e:
                print(f"chat: invalid JSON: {e}", file=sys.stderr)
                continue
            if not isinstance(obj, dict):
                print("chat: JSON root must be an object with ticket and prior_comments", file=sys.stderr)
                continue
            ticket_o = obj.get("ticket")
            prior_o = obj.get("prior_comments")
            if not isinstance(ticket_o, dict) or not isinstance(prior_o, list):
                print("chat: need ticket (object) and prior_comments (array)", file=sys.stderr)
                continue
            messages = messages_for_inference(
                approach="C",
                system_text=system_text,
                ticket=ticket_o,
                prior_comments=prior_o,
            )
            prompt = apply_chat_template_with_thinking(
                tok,
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=enable_thinking,
            )
            if debug_prompt:
                print("chat: --- prompt (debug) ---\n", prompt, "\nchat: --- end prompt ---", file=sys.stderr, sep="")
            inputs = tok(prompt, return_tensors="pt")
            dev = next(model.parameters()).device
            inputs = {k: v.to(dev) for k, v in inputs.items()}
            prompt_len = inputs["input_ids"].shape[1]
            out_ids = _hf_generate(
                model,
                tok,
                inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                repetition_penalty=1.0,
                top_p=None,
            )
            new_tokens = out_ids[0, prompt_len:]
            reply = _maybe_strip_thinking_for_display(
                tok.decode(new_tokens, skip_special_tokens=True).strip(),
                enable_thinking=enable_thinking,
            )
            print(f"Assistant: {reply}\n")
            if one_shot:
                break
            continue
        elif approach == "D":
            if summary_one_shot is not None:
                summary = summary_one_shot
            else:
                try:
                    summary = _read_multiline_input()
                except (EOFError, KeyboardInterrupt):
                    print(file=sys.stderr)
                    break
                if not summary:
                    continue
            messages = messages_for_inference(
                approach="D",
                system_text=system_text,
                ticket=ticket_stub(subject=subject),
                ticket_summary=summary,
            )
            prompt = apply_chat_template_with_thinking(
                tok,
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=enable_thinking,
            )
            if debug_prompt:
                print("chat: --- prompt (debug) ---\n", prompt, "\nchat: --- end prompt ---", file=sys.stderr, sep="")
            inputs = tok(prompt, return_tensors="pt")
            dev = next(model.parameters()).device
            inputs = {k: v.to(dev) for k, v in inputs.items()}
            prompt_len = inputs["input_ids"].shape[1]
            out_ids = _hf_generate(
                model,
                tok,
                inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                repetition_penalty=1.0,
                top_p=None,
            )
            new_tokens = out_ids[0, prompt_len:]
            reply = _maybe_strip_thinking_for_display(
                tok.decode(new_tokens, skip_special_tokens=True).strip(),
                enable_thinking=enable_thinking,
            )
            print(f"Assistant: {reply}\n")
            if one_shot:
                break
            continue

        messages = [
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_text},
        ]
        prompt = apply_chat_template_with_thinking(
            tok,
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=enable_thinking,
        )
        if debug_prompt:
            print("chat: --- prompt (debug) ---\n", prompt, "\nchat: --- end prompt ---", file=sys.stderr, sep="")

        inputs = tok(prompt, return_tensors="pt")
        dev = next(model.parameters()).device
        inputs = {k: v.to(dev) for k, v in inputs.items()}
        prompt_len = inputs["input_ids"].shape[1]
        out_ids = _hf_generate(
            model,
            tok,
            inputs,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            repetition_penalty=1.0,
            top_p=None,
        )
        new_tokens = out_ids[0, prompt_len:]
        reply = _maybe_strip_thinking_for_display(
            tok.decode(new_tokens, skip_special_tokens=True).strip(),
            enable_thinking=enable_thinking,
        )
        print(f"Assistant: {reply}\n")

        if one_shot:
            break


def _load_hf_model_and_tokenizer(model_dir: Path) -> tuple[Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(f"chat: loading {model_dir} ...", file=sys.stderr)
    tok = _load_tokenizer_compat(model_dir, tokenizer_cls=AutoTokenizer)
    try:
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            load_in_4bit=True,
            device_map="auto",
            trust_remote_code=True,
        )
    except Exception as e:
        print(f"chat: 4-bit load failed ({e}); trying bfloat16 without quantisation ...", file=sys.stderr)
        model = AutoModelForCausalLM.from_pretrained(
            str(model_dir),
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )
    if getattr(tok, "pad_token", None) is None:
        tok.pad_token = tok.eos_token
    return model, tok


def _load_tokenizer_compat(model_dir: Path, *, tokenizer_cls: Any | None = None) -> Any:
    """Load tokenizer across transformers versions with/without fix_mistral_regex support."""
    if tokenizer_cls is None:
        from transformers import AutoTokenizer as tokenizer_cls
    try:
        return tokenizer_cls.from_pretrained(
            str(model_dir),
            trust_remote_code=True,
            fix_mistral_regex=True,
        )
    except TypeError as e:
        msg = str(e)
        if "fix_mistral_regex" in msg and (
            "multiple values for keyword argument" in msg
            or "unexpected keyword argument" in msg
        ):
            print(
                "chat: tokenizer backend rejected fix_mistral_regex; retrying without it for compatibility.",
                file=sys.stderr,
            )
            return tokenizer_cls.from_pretrained(
                str(model_dir),
                trust_remote_code=True,
            )
        raise


def _hf_generate(
    model: Any,
    tok: Any,
    inputs: dict[str, Any],
    *,
    max_new_tokens: int,
    temperature: float,
    repetition_penalty: float,
    top_p: float | None,
) -> Any:
    import torch

    kwargs: dict[str, Any] = {
        **inputs,
        "max_new_tokens": max_new_tokens,
        "do_sample": True,
        "temperature": temperature,
        "pad_token_id": tok.pad_token_id,
        "repetition_penalty": repetition_penalty,
    }
    if top_p is not None:
        kwargs["top_p"] = top_p
    with torch.inference_mode():
        return model.generate(**kwargs)


def _generate_reply(
    *,
    model: Any,
    tok: Any,
    system_text: str,
    user_text: str,
    max_new_tokens: int,
    temperature: float,
    enable_thinking: bool,
    repetition_penalty: float,
    top_p: float | None,
) -> str:
    return _generate_reply_messages(
        model=model,
        tok=tok,
        messages=[
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_text},
        ],
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        enable_thinking=enable_thinking,
        repetition_penalty=repetition_penalty,
        top_p=top_p,
    )


def _messages_to_display_text(messages: list[dict[str, str]]) -> str:
    """Human-readable prompt for UI (not ShareGPT JSON). Skips system; labels each turn."""
    parts: list[str] = []
    for m in messages:
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        if role == "system":
            continue
        content = m.get("content")
        if not isinstance(content, str) or not content.strip():
            continue
        parts.append(f"[{role}]\n{content.strip()}")
    return "\n\n".join(parts)


def _generate_reply_messages(
    *,
    model: Any,
    tok: Any,
    messages: list[dict[str, str]],
    max_new_tokens: int,
    temperature: float,
    enable_thinking: bool,
    repetition_penalty: float,
    top_p: float | None,
) -> str:
    from training.train.chat_template_compat import apply_chat_template_with_thinking

    prompt = apply_chat_template_with_thinking(
        tok,
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=enable_thinking,
    )
    inputs = tok(prompt, return_tensors="pt")
    dev = next(model.parameters()).device
    inputs = {k: v.to(dev) for k, v in inputs.items()}
    prompt_len = inputs["input_ids"].shape[1]
    out_ids = _hf_generate(
        model,
        tok,
        inputs,
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        repetition_penalty=repetition_penalty,
        top_p=top_p,
    )
    new_tokens = out_ids[0, prompt_len:]
    raw = tok.decode(new_tokens, skip_special_tokens=True).strip()
    return _maybe_strip_thinking_for_display(raw, enable_thinking=enable_thinking)


def _run_hf_web(
    *,
    model_dir: Path,
    approach: str,
    system_text: str,
    max_new_tokens: int,
    temperature: float,
    enable_thinking: bool,
    host: str,
    port: int,
    repetition_penalty: float = 1.15,
    top_p: float = 0.9,
    summarise_endpoint: str | None = None,
) -> None:
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import HTMLResponse
    from pydantic import BaseModel
    from training.prompts.ticket_user_prompt import (
        format_approach_a_web,
        format_approach_b,
        messages_for_inference,
        ticket_stub,
    )
    import uvicorn

    model, tok = _load_hf_model_and_tokenizer(model_dir)
    app = FastAPI(title="support-trainer chat web")
    template_path = Path(__file__).with_name("templates") / "chat_web.html"
    html = template_path.read_text(encoding="utf-8")

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        return HTMLResponse(content=html)

    @app.get("/api/meta")
    def meta() -> dict[str, Any]:
        if approach == "A":
            fields = ["subject", "request", "user_text_override"]
        elif approach == "B":
            fields = ["subject", "summary"]
        elif approach == "C":
            fields = ["subject", "customer_message", "user_text_override"]
        elif approach == "D":
            fields = ["subject", "summary"]
        else:
            raise HTTPException(status_code=500, detail=f"Unsupported approach {approach!r}")
        return {
            "approach": approach,
            "system_prompt": system_text,
            "enable_thinking": enable_thinking,
            "fields": fields,
            "has_summarise": summarise_endpoint is not None,
            "defaults": {
                "max_new_tokens": max_new_tokens,
                "temperature": temperature,
                "repetition_penalty": repetition_penalty,
                "top_p": top_p,
            },
        }

    _summarise_system: str | None = None

    def _get_summarise_system() -> str:
        nonlocal _summarise_system
        if _summarise_system is None:
            prompt_path = Path(__file__).resolve().parents[2] / "config" / "prompts" / "summarise_ticket_system.txt"
            _summarise_system = prompt_path.read_text(encoding="utf-8").strip()
        return _summarise_system

    @app.post("/api/summarise")
    def summarise(req: dict[str, Any] = Body(default_factory=dict)) -> dict[str, Any]:
        if summarise_endpoint is None:
            raise HTTPException(status_code=400, detail="Summarise is not configured for this experiment.")
        subject = str(req.get("subject") or "").strip()
        description = str(req.get("description") or "").strip()
        if not description:
            raise HTTPException(status_code=400, detail="description is required.")
        from training.data.providers.openai_compat_provider import OpenAICompatProvider

        provider = OpenAICompatProvider(
            {"provider": "openai_compat", "openai_compat": {"endpoint": summarise_endpoint}}
        )
        system = _get_summarise_system()
        user = f"Subject: {subject}\n\n{description}" if subject else description
        try:
            raw = provider.query_text(system, user, {"max_tokens": 512, "temperature": 0.1})
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Summarise LLM error: {e}") from e
        return {"summary": raw}

    @app.post("/api/chat")
    def chat(req: dict[str, Any] = Body(default_factory=dict)) -> dict[str, Any]:
        subject = str(req.get("subject") or "")
        request_text = str(req.get("request") or "")
        summary = str(req.get("summary") or "")
        user_text_override = str(req.get("user_text_override") or "")
        ticket_json = str(req.get("ticket_json") or "")
        prior_comments_json = str(req.get("prior_comments_json") or "")
        customer_message = str(req.get("customer_message") or "").strip()
        raw_max_new_tokens = req.get("max_new_tokens")
        raw_temperature = req.get("temperature")
        raw_repetition_penalty = req.get("repetition_penalty")
        raw_top_p = req.get("top_p")

        req_max_new_tokens: int | None
        req_temperature: float | None
        req_repetition_penalty: float | None
        req_top_p: float | None
        try:
            req_max_new_tokens = None if raw_max_new_tokens is None else int(raw_max_new_tokens)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="max_new_tokens must be an integer.")
        try:
            req_temperature = None if raw_temperature is None else float(raw_temperature)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="temperature must be a number.")
        try:
            req_repetition_penalty = None if raw_repetition_penalty is None else float(raw_repetition_penalty)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="repetition_penalty must be a number.")
        try:
            req_top_p = None if raw_top_p is None else float(raw_top_p)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="top_p must be a number.")

        gen_repetition_penalty = repetition_penalty if req_repetition_penalty is None else req_repetition_penalty
        gen_top_p = top_p if req_top_p is None else req_top_p
        if gen_repetition_penalty <= 0 or gen_repetition_penalty > 10:
            raise HTTPException(
                status_code=400,
                detail="repetition_penalty must be greater than 0 and at most 10.",
            )
        if not (0 < gen_top_p <= 1.0):
            raise HTTPException(status_code=400, detail="top_p must be in (0, 1].")

        if approach == "A":
            if user_text_override.strip():
                user_text = user_text_override.strip()
            else:
                if not request_text.strip():
                    raise HTTPException(status_code=400, detail="Approach A requires Request.")
                user_text = format_approach_a_web(
                    subject=subject,
                    request=request_text,
                )
        elif approach == "B":
            if not summary.strip():
                raise HTTPException(status_code=400, detail="Approach B requires Problem summary.")
            user_text = format_approach_b(
                ticket_stub(subject=subject),
                summary,
            )
            reply = _generate_reply(
                model=model,
                tok=tok,
                system_text=system_text,
                user_text=user_text,
                max_new_tokens=req_max_new_tokens if req_max_new_tokens is not None else max_new_tokens,
                temperature=req_temperature if req_temperature is not None else temperature,
                enable_thinking=enable_thinking,
                repetition_penalty=gen_repetition_penalty,
                top_p=gen_top_p,
            )
            return {"reply": reply, "user_text": user_text}
        elif approach == "C":
            if user_text_override.strip():
                try:
                    parsed = json.loads(user_text_override)
                except json.JSONDecodeError as e:
                    raise HTTPException(status_code=400, detail=f"user_text_override must be JSON: {e}") from e
                if isinstance(parsed, list):
                    chat_msgs = parsed
                elif isinstance(parsed, dict) and isinstance(parsed.get("messages"), list):
                    chat_msgs = parsed["messages"]
                else:
                    raise HTTPException(status_code=400, detail="Override C: JSON array of messages or {messages: [...]}.")
                reply = _generate_reply_messages(
                    model=model,
                    tok=tok,
                    messages=chat_msgs,
                    max_new_tokens=req_max_new_tokens if req_max_new_tokens is not None else max_new_tokens,
                    temperature=req_temperature if req_temperature is not None else temperature,
                    enable_thinking=enable_thinking,
                    repetition_penalty=gen_repetition_penalty,
                    top_p=gen_top_p,
                )
                return {"reply": reply, "user_text": _messages_to_display_text(chat_msgs)}
            if customer_message:
                subj = subject.strip() or "(no subject)"
                ticket_o: dict[str, Any] = {
                    "subject": subj,
                    "tags": [],
                    "description": customer_message,
                }
                prior_o: list[dict[str, Any]] = []
                chat_msgs = messages_for_inference(
                    approach="C",
                    system_text=system_text,
                    ticket=ticket_o,
                    prior_comments=prior_o,
                )
                reply = _generate_reply_messages(
                    model=model,
                    tok=tok,
                    messages=chat_msgs,
                    max_new_tokens=req_max_new_tokens if req_max_new_tokens is not None else max_new_tokens,
                    temperature=req_temperature if req_temperature is not None else temperature,
                    enable_thinking=enable_thinking,
                    repetition_penalty=gen_repetition_penalty,
                    top_p=gen_top_p,
                )
                return {"reply": reply, "user_text": _messages_to_display_text(chat_msgs)}
            if not ticket_json.strip() or not prior_comments_json.strip():
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Approach C requires a customer message (plain text), or user_text_override (JSON messages). "
                        "API clients may also POST ticket_json and prior_comments_json (generic row shapes)."
                    ),
                )
            try:
                ticket_o = json.loads(ticket_json)
                prior_o = json.loads(prior_comments_json)
            except json.JSONDecodeError as e:
                raise HTTPException(status_code=400, detail=f"Invalid JSON: {e}") from e
            if not isinstance(ticket_o, dict) or not isinstance(prior_o, list):
                raise HTTPException(status_code=400, detail="ticket_json must be an object; prior_comments_json an array.")
            chat_msgs = messages_for_inference(
                approach="C",
                system_text=system_text,
                ticket=ticket_o,
                prior_comments=prior_o,
            )
            reply = _generate_reply_messages(
                model=model,
                tok=tok,
                messages=chat_msgs,
                max_new_tokens=req_max_new_tokens if req_max_new_tokens is not None else max_new_tokens,
                temperature=req_temperature if req_temperature is not None else temperature,
                enable_thinking=enable_thinking,
                repetition_penalty=gen_repetition_penalty,
                top_p=gen_top_p,
            )
            return {"reply": reply, "user_text": _messages_to_display_text(chat_msgs)}
        elif approach == "D":
            if not summary.strip():
                raise HTTPException(status_code=400, detail="Approach D requires Problem summary.")
            chat_msgs = messages_for_inference(
                approach="D",
                system_text=system_text,
                ticket=ticket_stub(subject=subject),
                ticket_summary=summary,
            )
            reply = _generate_reply_messages(
                model=model,
                tok=tok,
                messages=chat_msgs,
                max_new_tokens=req_max_new_tokens if req_max_new_tokens is not None else max_new_tokens,
                temperature=req_temperature if req_temperature is not None else temperature,
                enable_thinking=enable_thinking,
                repetition_penalty=gen_repetition_penalty,
                top_p=gen_top_p,
            )
            return {"reply": reply, "user_text": _messages_to_display_text(chat_msgs)}
        else:
            raise HTTPException(status_code=500, detail=f"Unsupported approach {approach!r}")

        reply = _generate_reply(
            model=model,
            tok=tok,
            system_text=system_text,
            user_text=user_text,
            max_new_tokens=req_max_new_tokens if req_max_new_tokens is not None else max_new_tokens,
            temperature=req_temperature if req_temperature is not None else temperature,
            enable_thinking=enable_thinking,
            repetition_penalty=gen_repetition_penalty,
            top_p=gen_top_p,
        )
        return {"reply": reply, "user_text": user_text}

    print(f"chat: web UI on http://{host}:{port} (approach {approach})", file=sys.stderr)
    uvicorn.run(app, host=host, port=port, log_level="warning")


def main() -> None:
    p = argparse.ArgumentParser(description="Interactive chat with an experiment’s exported model (WSL2 / local).")
    p.add_argument(
        "--experiment",
        required=True,
        type=str,
        metavar="NAME_OR_PATH",
        help="Experiment name (e.g. baseline-qwen35-s) or path under server/ to data/experiments/.../artifacts",
    )
    p.add_argument("--max-new-tokens", type=int, default=512)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument(
        "--web",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Run browser UI (default: on). Use --no-web for terminal chat.",
    )
    p.add_argument("--web-host", default="127.0.0.1", help="Web UI bind host")
    p.add_argument("--web-port", type=int, default=8008, help="Web UI bind port")
    p.add_argument(
        "--debug-prompt",
        action="store_true",
        help="Print the full constructed prompt to stderr before generation",
    )
    p.add_argument(
        "--subject",
        default="",
        help="Approach B: ticket subject (optional)",
    )
    p.add_argument(
        "--summary",
        default=None,
        metavar="TEXT",
        help="Approach B: problem summary for a single generation then exit (non-interactive)",
    )
    p.add_argument(
        "--user-file",
        type=Path,
        default=None,
        help="Approach A: read user prompt from this file (one shot), then exit",
    )
    p.add_argument(
        "--stdin-user",
        action="store_true",
        help="Approach A: read full user prompt from stdin (one shot), then exit",
    )
    args, unknown = p.parse_known_args()

    here = _here()
    artifacts = resolve_artifacts_dir(args.experiment)
    exp_dir = resolve_experiment_dir(artifacts)
    manifest, prompt_cfg = load_training_context(exp_dir)
    approach = prompt_cfg.approach
    enable_thinking = prompt_cfg.enable_thinking

    target, kind = pick_inference_target(artifacts)
    if kind == "gguf":
        if args.web:
            raise SystemExit("chat: --web is only supported for merged-hf/hf-sharded (not gguf). Use --no-web.")
        extra = list(unknown)
        if extra and extra[0] == "--":
            extra = extra[1:]
        _run_gguf_chat(target, extra)
        return
    if unknown:
        raise SystemExit(f"chat: unknown arguments (HF path): {unknown}")

    if args.web:
        if args.summary is not None or args.user_file is not None or args.stdin_user:
            raise SystemExit("chat: --summary/--user-file/--stdin-user are terminal-only options. Use --no-web.")
        system_text = _append_chat_system_extra(
            load_system_prompt(here, manifest),
            prompt_cfg.chat_system_message_extra,
        )
        _run_hf_web(
            model_dir=target,
            approach=approach,
            system_text=system_text,
            max_new_tokens=args.max_new_tokens,
            temperature=args.temperature,
            enable_thinking=enable_thinking,
            host=args.web_host,
            port=args.web_port,
            repetition_penalty=1.15,
            top_p=0.9,
            summarise_endpoint=prompt_cfg.summarise_endpoint,
        )
        return

    _run_hf_chat(
        target,
        max_new_tokens=args.max_new_tokens,
        temperature=args.temperature,
        enable_thinking=enable_thinking,
        chat_system_message_extra=prompt_cfg.chat_system_message_extra,
        here=here,
        manifest=manifest,
        approach=approach,
        debug_prompt=args.debug_prompt,
        subject=args.subject,
        summary_one_shot=args.summary,
        user_file=args.user_file,
        stdin_user=args.stdin_user,
    )


if __name__ == "__main__":
    main()
