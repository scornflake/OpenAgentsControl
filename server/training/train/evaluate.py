"""Stage 10 evaluation runner: build datasets, generate, judge, and report."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import time
from pathlib import Path
from typing import Any

import yaml

from training.openai_endpoints import resolve_named_openai_endpoint
from training.platinum_store import default_platinum_path, load_platinum
from training.prompts.ticket_user_prompt import (
    build_messages_from_generic_row,
    ticket_prompt_text_from_messages,
)
from training.train.evaluation_report_html import write_evaluation_html
from training.train.generate_batch import run_generate_batch
from training.train.judge import run_judge


class Stage10Logger:
    def __init__(self) -> None:
        self._start = time.monotonic()
        self._phase_start: float | None = None
        self._phase_name: str | None = None

    def _stamp(self) -> str:
        return datetime.now(timezone.utc).strftime("%H:%M:%S")

    def _elapsed(self, since: float | None = None) -> str:
        base = self._start if since is None else since
        secs = int(max(0.0, time.monotonic() - base))
        mm, ss = divmod(secs, 60)
        hh, mm = divmod(mm, 60)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    def info(self, msg: str) -> None:
        print(f"[{self._stamp()}] {msg}")

    def phase_start(self, name: str) -> None:
        self._phase_name = name
        self._phase_start = time.monotonic()
        self.info(f"Stage10: {name} ...")

    def phase_done(self, extra: str = "") -> None:
        if self._phase_name is None or self._phase_start is None:
            return
        suffix = f" ({extra})" if extra else ""
        self.info(f"Stage10: {self._phase_name} done in {self._elapsed(self._phase_start)}{suffix}")
        self._phase_name = None
        self._phase_start = None

    def progress_tick(self, *, label: str, current: int, total: int) -> None:
        if total <= 0:
            self.info(f"{label}: 0/0")
            return
        if current == 1 or current == total or current % 25 == 0:
            self.info(f"{label}: {current}/{total}")

    def total_elapsed(self) -> str:
        return self._elapsed()


def _here() -> Path:
    return Path(__file__).resolve().parents[2]


def _resolve_experiment_dir(raw: str) -> Path:
    base = _here()
    p = Path(raw)
    if not p.is_absolute():
        p = (base / raw).resolve()
    else:
        p = p.resolve()
    if p.name == "artifacts":
        return p.parent
    if (p / "training_config.yaml").is_file():
        return p
    cand = (base / "data" / "experiments" / raw).resolve()
    if (cand / "training_config.yaml").is_file():
        return cand
    raise SystemExit(f"evaluate: cannot resolve experiment dir from {raw!r}")


def _load_yaml(path: Path) -> dict[str, Any]:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise SystemExit(f"evaluate: expected mapping YAML at {path}")
    return doc


def _month_key(dt: datetime) -> tuple[int, int]:
    return (dt.year, dt.month)


def _month_shift(year: int, month: int, delta: int) -> tuple[int, int]:
    idx = year * 12 + (month - 1) + delta
    ny = idx // 12
    nm = idx % 12 + 1
    return ny, nm


def _parse_dt(raw: str | None) -> datetime | None:
    if not raw or not isinstance(raw, str):
        return None
    s = raw.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if isinstance(obj, dict):
                out.append(obj)
    return out


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _safe_slug(s: str) -> str:
    keep = []
    for ch in s:
        if ch.isalnum() or ch in ("-", "_", "."):
            keep.append(ch)
        else:
            keep.append("-")
    out = "".join(keep).strip("-")
    return out or "evaluation"


def _next_eval_dir(root: Path, base_name: str) -> tuple[Path, int]:
    root.mkdir(parents=True, exist_ok=True)
    i = 1
    while True:
        cand = root / f"{base_name}-{i}"
        if not cand.exists():
            return cand, i
        i += 1


def _load_rows_for_eval(dataset_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    sft = dataset_dir / "sft"
    for split in ("train", "val", "test"):
        p = sft / f"{split}.jsonl"
        if not p.is_file():
            continue
        for row in _read_jsonl(p):
            row["__source_split"] = split
            rows.append(row)
    return rows


def _ticket_dates_from_manifest(dataset_dir: Path) -> dict[int, datetime]:
    mp = dataset_dir / "sft" / "export_manifest.json"
    if not mp.is_file():
        raise SystemExit(f"evaluate: missing {mp}")
    data = json.loads(mp.read_text(encoding="utf-8"))
    tickets_raw = data.get("tickets_ndjson", "")
    tickets_path = Path(str(tickets_raw))
    if not tickets_path.is_absolute():
        tickets_path = (_here() / tickets_path).resolve()
    else:
        tickets_path = tickets_path.resolve()
    if not tickets_path.is_file():
        raise SystemExit(f"evaluate: tickets NDJSON missing from export manifest: {tickets_path}")
    by_tid: dict[int, datetime] = {}
    with tickets_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            t = obj.get("ticket")
            if not isinstance(t, dict):
                continue
            tid = t.get("id")
            if not isinstance(tid, int):
                continue
            dt = _parse_dt(t.get("created_at"))
            if dt is not None:
                by_tid[tid] = dt
    return by_tid


def _user_prompt_from_generic_row(row: dict[str, Any], approach: str) -> str:
    try:
        msgs = build_messages_from_generic_row(row, approach=approach)
    except ValueError:
        return ""
    return ticket_prompt_text_from_messages(msgs)


def _len_bucket(row: dict[str, Any], approach: str) -> str:
    ticket = _user_prompt_from_generic_row(row, approach)
    n = len(ticket)
    if n < 700:
        return "short"
    if n < 2200:
        return "medium"
    return "long"


def _era_bucket(dt: datetime) -> str:
    if dt.year <= 2021:
        return "2020-2021"
    if dt.year <= 2023:
        return "2022-2023"
    return "2024+"


def _sample_hash_benchmark(rows: list[dict[str, Any]], n: int, seed: int, approach: str) -> list[dict[str, Any]]:
    keyed: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        dt = row.get("__created_at")
        if not isinstance(dt, datetime):
            continue
        answered = "answered_true" if bool(row.get("answered")) else "answered_false"
        key = (_era_bucket(dt), answered, _len_bucket(row, approach))
        keyed[key].append(row)
    groups = sorted(keyed.items(), key=lambda kv: kv[0])
    if not groups:
        return []
    rng = random.Random(seed)
    total = sum(len(v) for _, v in groups)
    targets: dict[tuple[str, str, str], int] = {}
    for key, vals in groups:
        t = round(n * (len(vals) / total))
        targets[key] = max(1, min(len(vals), int(t)))
    picked: list[dict[str, Any]] = []
    for key, vals in groups:
        k = targets[key]
        pool = sorted(vals, key=lambda r: (int(r.get("ticket_id", -1)), int(r.get("comment_idx", -1))))
        rng.shuffle(pool)
        picked.extend(pool[:k])
    if len(picked) > n:
        rng.shuffle(picked)
        picked = picked[:n]
    elif len(picked) < n:
        rest = [r for _, vals in groups for r in vals if r not in picked]
        rng.shuffle(rest)
        picked.extend(rest[: max(0, n - len(picked))])
    picked = sorted(
        picked,
        key=lambda r: (int(r.get("ticket_id", -1)), int(r.get("comment_idx", -1))),
    )
    return picked


def _apply_temporal_windows(
    rows: list[dict[str, Any]],
    *,
    val_months: int,
    test_months: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, str]]:
    dated = [r for r in rows if isinstance(r.get("__created_at"), datetime)]
    if not dated:
        return [], [], {}
    max_dt = max(r["__created_at"] for r in dated)
    y, m = _month_key(max_dt)
    test_start = _month_shift(y, m, -(test_months - 1))
    val_start = _month_shift(test_start[0], test_start[1], -val_months)
    val_end = _month_shift(test_start[0], test_start[1], -1)

    def in_month_range(dt: datetime, start: tuple[int, int], end: tuple[int, int]) -> bool:
        cur = _month_key(dt)
        return start <= cur <= end

    temporal_val = [r for r in dated if in_month_range(r["__created_at"], val_start, val_end)]
    temporal_test = [r for r in dated if in_month_range(r["__created_at"], test_start, (y, m))]
    windows = {
        "val_start": f"{val_start[0]:04d}-{val_start[1]:02d}",
        "val_end": f"{val_end[0]:04d}-{val_end[1]:02d}",
        "test_start": f"{test_start[0]:04d}-{test_start[1]:02d}",
        "test_end": f"{y:04d}-{m:02d}",
    }
    return temporal_val, temporal_test, windows


def _platinum_counts_for_rows(
    ds_rows: list[dict[str, Any]], platinum: dict[int, Any]
) -> tuple[int, int]:
    """Returns (count using platinum gold, count using SFT gold only)."""
    if not platinum:
        return 0, len(ds_rows)
    pids = frozenset(platinum.keys())
    pc = 0
    for r in ds_rows:
        tid = r.get("ticket_id")
        if isinstance(tid, int) and tid in pids:
            pc += 1
    return pc, len(ds_rows) - pc


def run_preflight_confirm(
    *,
    log: Stage10Logger,
    platinum_path: Path,
    platinum: dict[int, Any],
    ds_def: list[tuple[str, list[dict[str, Any]]]],
    dataset_dir: Path,
    exp_name: str,
    auto_yes: bool,
) -> None:
    lines: list[str] = [
        "Stage10 preflight",
        f"  experiment={exp_name}",
        f"  dataset_dir={dataset_dir}",
        f"  platinum_path={platinum_path}",
        f"  platinum_rows_loaded={len(platinum)}",
    ]
    for ds_name, ds_rows in ds_def:
        pg, sf = _platinum_counts_for_rows(ds_rows, platinum)
        lines.append(f"  {ds_name}: total_rows={len(ds_rows)} gold_from_platinum={pg} gold_from_sft_only={sf}")
    for line in lines:
        log.info(line)
    if auto_yes:
        return
    try:
        ans = input("Continue with evaluation? [y/N] ").strip().lower()
    except EOFError:
        ans = ""
    if ans not in ("y", "yes"):
        raise SystemExit("evaluate: aborted by user (no confirmation)")


def _counts_from_judgments(path: Path) -> dict[str, int]:
    counts: Counter[str] = Counter()
    total = 0
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            total += 1
            sv = obj.get("schema_version")
            if sv != 2:
                raise SystemExit(f"evaluate: invalid judgment schema_version in {path}: expected 2, got {sv!r}")
            winner = obj.get("winner")
            if winner not in ("A", "B", "TIE"):
                raise SystemExit(f"evaluate: invalid winner in {path}: {winner!r}")
            counts[winner] += 1
    return {"A": int(counts["A"]), "B": int(counts["B"]), "TIE": int(counts["TIE"]), "total": int(total)}


def _read_answers_sha256(dataset_dir: Path) -> str:
    mp = dataset_dir / "sft" / "export_manifest.json"
    if not mp.is_file():
        raise SystemExit(f"evaluate: missing {mp} (run export-sft)")
    data = json.loads(mp.read_text(encoding="utf-8"))
    h = data.get("answers_sha256")
    if not isinstance(h, str) or len(h) != 64:
        raise SystemExit(f"evaluate: invalid or missing answers_sha256 in {mp}")
    return h


def _write_hash_benchmark_file(
    path: Path,
    *,
    answers_sha256: str,
    seed: int,
    hash_rows: list[dict[str, Any]],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    freeze = {
        "schema_version": 2,
        "answers_sha256": answers_sha256,
        "seed": seed,
        "size": len(hash_rows),
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rows": [
            {"ticket_id": int(r.get("ticket_id", -1)), "comment_idx": int(r.get("comment_idx", -1))}
            for r in hash_rows
            if isinstance(r.get("ticket_id"), int) and isinstance(r.get("comment_idx"), int)
        ],
    }
    path.write_text(json.dumps(freeze, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


@dataclass
class EvalPaths:
    eval_dir: Path
    datasets_dir: Path
    generations_dir: Path
    judgments_dir: Path


def _init_eval_paths(root: Path, experiment_name: str) -> tuple[EvalPaths, int]:
    base_name = _safe_slug(experiment_name)
    eval_dir, n = _next_eval_dir(root, base_name)
    paths = EvalPaths(
        eval_dir=eval_dir,
        datasets_dir=eval_dir / "datasets",
        generations_dir=eval_dir / "generations",
        judgments_dir=eval_dir / "judgments",
    )
    paths.datasets_dir.mkdir(parents=True, exist_ok=True)
    paths.generations_dir.mkdir(parents=True, exist_ok=True)
    paths.judgments_dir.mkdir(parents=True, exist_ok=True)
    return paths, n


def main() -> None:
    log = Stage10Logger()
    p = argparse.ArgumentParser(description="Stage 10 evaluation runner.")
    p.add_argument("--experiment", required=True, help="Experiment name or path under server/data/experiments")
    p.add_argument(
        "--endpoint",
        required=True,
        help="Named endpoint for generation (key in config/openai_endpoints.yaml)",
    )
    p.add_argument(
        "--judge-endpoint",
        default="",
        help="Named endpoint for judge model (defaults to --endpoint)",
    )
    p.add_argument("--seed", type=int, default=42, help="Random seed for deterministic sampling")
    p.add_argument("--hash-size", type=int, default=150, help="Frozen hash benchmark size (default: 150)")
    p.add_argument("--temporal-val-months", type=int, default=3, help="Temporal validation window months (default: 3)")
    p.add_argument("--temporal-test-months", type=int, default=6, help="Temporal test window months (default: 6)")
    p.add_argument("--max-new-tokens", type=int, default=1024, help="Max generated tokens per example")
    p.add_argument("--temperature", type=float, default=0.0, help="Generation temperature")
    p.add_argument("--judge-max-tokens", type=int, default=300, help="Judge max output tokens")
    p.add_argument("--judge-temperature", type=float, default=0.0, help="Judge temperature")
    p.add_argument(
        "--hash-manifest",
        type=Path,
        default=None,
        help="Override frozen hash benchmark JSON (default: data/evaluations/hash_benchmarks/<answers_sha256>.json)",
    )
    here_default = _here()
    _default_judge_cache = here_default / "data" / "eval_cache" / "judge"
    p.add_argument(
        "--judge-cache-dir",
        type=Path,
        default=_default_judge_cache,
        help=f"Disk cache for judge API responses (default: {_default_judge_cache})",
    )
    p.add_argument("--no-judge-cache", action="store_true", help="Disable judge disk cache")
    p.add_argument(
        "--platinum-path",
        type=Path,
        default=None,
        help="Platinum JSONL (default: data/evaluations/platinum/platinum.jsonl under server/)",
    )
    p.add_argument(
        "--yes",
        action="store_true",
        help="Skip interactive preflight confirmation (for scripts/CI)",
    )
    args = p.parse_args()
    run_started = time.monotonic()

    log.phase_start("Setup")
    gen_ep = resolve_named_openai_endpoint(args.endpoint)
    judge_name = args.judge_endpoint.strip() or args.endpoint
    judge_ep = resolve_named_openai_endpoint(judge_name)
    log.info(f"endpoint parallel generation={gen_ep['parallel']} judge={judge_ep['parallel']}")

    here = _here()
    exp_dir = _resolve_experiment_dir(args.experiment)
    log.info(f"experiment={exp_dir.name}")
    train_cfg = _load_yaml(exp_dir / "training_config.yaml")
    dataset_dir_raw = train_cfg.get("dataset_dir")
    if not isinstance(dataset_dir_raw, str) or not dataset_dir_raw.strip():
        raise SystemExit(f"evaluate: missing dataset_dir in {exp_dir / 'training_config.yaml'}")
    approach = train_cfg.get("approach")
    if approach not in ("A", "B", "C", "D"):
        raise SystemExit(f"evaluate: training_config.yaml must set approach: A|B|C|D (got {approach!r})")
    raw_enable_thinking = train_cfg.get("enable_thinking", False)
    if not isinstance(raw_enable_thinking, bool):
        raise SystemExit(
            f"evaluate: training_config.yaml enable_thinking must be true/false (got {raw_enable_thinking!r})"
        )
    enable_thinking = raw_enable_thinking
    dataset_dir = (here / dataset_dir_raw).resolve() if not Path(dataset_dir_raw).is_absolute() else Path(dataset_dir_raw).resolve()
    log.info(f"dataset_dir={dataset_dir}")
    log.info(f"approach={approach}")
    log.info(f"enable_thinking={enable_thinking}")

    rows = _load_rows_for_eval(dataset_dir)
    if not rows:
        raise SystemExit(f"evaluate: no sft rows found under {dataset_dir / 'sft'}")
    ticket_dates = _ticket_dates_from_manifest(dataset_dir)
    enriched: list[dict[str, Any]] = []
    for row in rows:
        out = dict(row)
        tid = out.get("ticket_id")
        if isinstance(tid, int) and tid in ticket_dates:
            out["__created_at"] = ticket_dates[tid]
        enriched.append(out)

    temporal_val, temporal_test, windows = _apply_temporal_windows(
        enriched, val_months=args.temporal_val_months, test_months=args.temporal_test_months
    )
    log.info(
        "temporal windows "
        f"val={windows.get('val_start','?')}..{windows.get('val_end','?')} "
        f"test={windows.get('test_start','?')}..{windows.get('test_end','?')}"
    )
    log.info(f"temporal counts val={len(temporal_val)} test={len(temporal_test)}")

    eval_root = here / "data" / "evaluations"
    paths, run_n = _init_eval_paths(eval_root, exp_dir.name)
    log.info(f"output={paths.eval_dir} (run #{run_n})")

    answers_sha256 = _read_answers_sha256(dataset_dir)
    keyed_hash_path = eval_root / "hash_benchmarks" / f"{answers_sha256}.json"
    legacy_hash_path = eval_root / "hash_benchmark_v1.json"
    explicit_hash_override = args.hash_manifest is not None

    if args.hash_manifest is not None:
        load_path = args.hash_manifest.resolve()
    else:
        if keyed_hash_path.is_file():
            load_path = keyed_hash_path
        elif legacy_hash_path.is_file():
            log.info(f"evaluate: using legacy hash benchmark {legacy_hash_path}; prefer {keyed_hash_path} after migration")
            load_path = legacy_hash_path
        else:
            load_path = keyed_hash_path

    hash_manifest_path_used: Path
    if load_path.is_file():
        log.info(f"loading frozen hash benchmark {load_path}")
        manifest_data = json.loads(load_path.read_text(encoding="utf-8"))
        file_ans = manifest_data.get("answers_sha256")
        if file_ans is not None and file_ans != answers_sha256:
            raise SystemExit(
                f"evaluate: hash benchmark {load_path} has answers_sha256={file_ans!r} "
                f"but {dataset_dir / 'sft' / 'export_manifest.json'} has {answers_sha256!r}"
            )
        ids = {
            (int(x["ticket_id"]), int(x["comment_idx"]))
            for x in manifest_data.get("rows", [])
            if isinstance(x, dict) and isinstance(x.get("ticket_id"), int) and isinstance(x.get("comment_idx"), int)
        }
        hash_rows = [
            r
            for r in enriched
            if isinstance(r.get("ticket_id"), int)
            and isinstance(r.get("comment_idx"), int)
            and (int(r["ticket_id"]), int(r["comment_idx"])) in ids
        ]
        if file_ans is None and not keyed_hash_path.is_file():
            _write_hash_benchmark_file(
                keyed_hash_path,
                answers_sha256=answers_sha256,
                seed=int(manifest_data.get("seed", args.seed)),
                hash_rows=hash_rows,
            )
            log.info(f"evaluate: migrated hash benchmark (schema v2) → {keyed_hash_path}")
        if explicit_hash_override:
            hash_manifest_path_used = load_path
        else:
            hash_manifest_path_used = keyed_hash_path if keyed_hash_path.is_file() else load_path
    else:
        log.info(
            f"evaluate: creating frozen hash benchmark (size target={args.hash_size}, seed={args.seed}) "
            f"at {load_path}"
        )
        hash_rows = _sample_hash_benchmark(enriched, n=args.hash_size, seed=args.seed, approach=approach)
        _write_hash_benchmark_file(
            keyed_hash_path,
            answers_sha256=answers_sha256,
            seed=args.seed,
            hash_rows=hash_rows,
        )
        hash_manifest_path_used = keyed_hash_path
    log.phase_done(extra=f"eval_id={paths.eval_dir.name}")

    platinum_path = args.platinum_path.resolve() if args.platinum_path is not None else default_platinum_path(here)
    platinum = load_platinum(platinum_path)
    ds_def: list[tuple[str, list[dict[str, Any]]]] = [
        ("temporal_val_recent", temporal_val),
        ("temporal_test_recent", temporal_test),
        ("hash_benchmark", hash_rows),
    ]
    run_preflight_confirm(
        log=log,
        platinum_path=platinum_path,
        platinum=platinum,
        ds_def=ds_def,
        dataset_dir=dataset_dir,
        exp_name=exp_dir.name,
        auto_yes=bool(args.yes),
    )

    log.phase_start("Dataset build")
    dataset_paths: dict[str, Path] = {}
    dataset_rows: list[dict[str, Any]] = []
    overall = Counter()
    for idx, (ds_name, ds_rows) in enumerate(ds_def, 1):
        log.info(f"[{idx}/{len(ds_def)}] prepare {ds_name} rows={len(ds_rows)}")
        dataset_path = paths.datasets_dir / f"{ds_name}.jsonl"
        clean_rows: list[dict[str, Any]] = []
        for r in ds_rows:
            msgs = build_messages_from_generic_row(r, approach=approach)
            clean_rows.append(
                {
                    "messages": msgs,
                    "ticket_id": r.get("ticket_id"),
                    "comment_idx": r.get("comment_idx"),
                    "answered": bool(r.get("answered")),
                    "ticket_prompt": ticket_prompt_text_from_messages(msgs),
                }
            )
        _write_jsonl(dataset_path, clean_rows)
        dataset_paths[ds_name] = dataset_path
    log.phase_done(extra=f"datasets={len(ds_def)}")

    log.phase_start("Generation")
    generated_dirs: dict[str, Path] = {}
    total_ds = len(ds_def)
    for idx, (ds_name, ds_rows) in enumerate(ds_def, 1):
        gen_out_dir = paths.generations_dir / ds_name
        generated_dirs[ds_name] = gen_out_dir
        log.info(f"[{idx}/{total_ds}] generate {ds_name} rows={len(ds_rows)}")
        run_generate_batch(
            test_path=dataset_paths[ds_name],
            output_dir=gen_out_dir,
            base_url=gen_ep["base_url"],
            api_key=gen_ep["api_key"],
            model=gen_ep["model"],
            max_tokens=args.max_new_tokens,
            temperature=args.temperature,
            completion_tokens_param=str(gen_ep.get("completion_tokens_param", "max_tokens")),
            dataset_name=ds_name,
            evaluation_id=paths.eval_dir.name,
            progress_label=f"generate:{ds_name}",
            progress_every=25,
            parallel=int(gen_ep["parallel"]),
            platinum_by_ticket=platinum if platinum else None,
            enable_thinking=enable_thinking,
        )
    log.phase_done(extra=f"datasets={len(generated_dirs)}")

    judge_cache_dir: Path | None = None if args.no_judge_cache else args.judge_cache_dir.resolve()

    log.phase_start("Judging")
    for idx, (ds_name, ds_rows) in enumerate(ds_def, 1):
        judge_out = paths.judgments_dir / f"{ds_name}.jsonl"
        log.info(f"[{idx}/{total_ds}] judge {ds_name} rows={len(ds_rows)}")
        run_judge(
            gen_dir=generated_dirs[ds_name],
            out_path=judge_out,
            base_url=judge_ep["base_url"],
            api_key=judge_ep["api_key"],
            judge_model=judge_ep["model"],
            max_tokens=args.judge_max_tokens,
            temperature=args.judge_temperature,
            progress_label=f"judge:{ds_name}",
            progress_every=25,
            parallel=int(judge_ep["parallel"]),
            cache_dir=judge_cache_dir,
            completion_tokens_param=str(judge_ep.get("completion_tokens_param", "max_tokens")),
        )
        counts = _counts_from_judgments(judge_out)
        log.info(
            f"[{idx}/{len(ds_def)}] {ds_name} results "
            f"A={counts.get('A',0)} B={counts.get('B',0)} TIE={counts.get('TIE',0)} total={counts.get('total',0)}"
        )
        overall.update(counts)
        pg, sf = _platinum_counts_for_rows(ds_rows, platinum)
        dataset_rows.append(
            {
                "name": ds_name,
                "rows": len(ds_rows),
                "counts": counts,
                "platinum_gold_rows": pg,
                "sft_gold_rows": sf,
            }
        )
    log.phase_done(extra=f"datasets={len(ds_def)}")

    metrics = {
        "schema_version": 2,
        "overall_counts": {
            "A": int(overall.get("A", 0)),
            "B": int(overall.get("B", 0)),
            "TIE": int(overall.get("TIE", 0)),
            "total": int(overall.get("total", 0)),
        },
        "validation": {
            "judgment_schema_version": 2,
            "strict_json": True,
            "invalid_rows": 0,
        },
        "platinum": {
            "path": str(platinum_path.resolve()),
            "rows_loaded": len(platinum),
        },
        "datasets": dataset_rows,
    }
    (paths.eval_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    manifest = {
        "schema_version": 2,
        "evaluation_id": paths.eval_dir.name,
        "run_n": run_n,
        "experiment": exp_dir.name,
        "experiment_dir": str(exp_dir),
        "dataset_dir": str(dataset_dir),
        "answers_sha256": answers_sha256,
        "policy": "dual_temporal_hash",
        "approach": approach,
        "temporal_windows": windows,
        "hash_manifest": str(hash_manifest_path_used.resolve()),
        "seed": args.seed,
        "endpoint": gen_ep["name"],
        "judge_endpoint": judge_ep["name"],
        "model": gen_ep["model"],
        "judge_model": judge_ep["model"],
        "generation": {
            "max_new_tokens": args.max_new_tokens,
            "temperature": args.temperature,
            "parallel": int(gen_ep["parallel"]),
            "enable_thinking": enable_thinking,
        },
        "judge": {
            "max_tokens": args.judge_max_tokens,
            "temperature": args.judge_temperature,
            "parallel": int(judge_ep["parallel"]),
        },
        "judge_cache": {
            "enabled": judge_cache_dir is not None,
            "dir": str(judge_cache_dir) if judge_cache_dir is not None else None,
        },
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "config_hash_sha256": hashlib.sha256((exp_dir / "training_config.yaml").read_bytes()).hexdigest(),
        "platinum": {
            "path": str(platinum_path.resolve()),
            "rows_loaded": len(platinum),
        },
    }
    (paths.eval_dir / "evaluation_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    log.phase_start("Reports")
    log.info("writing evaluation HTML report")
    write_evaluation_html(
        out_path=paths.eval_dir / "evaluation.html",
        manifest=manifest,
        metrics=metrics,
        dataset_rows=dataset_rows,
    )
    log.info(
        "overall "
        f"A={metrics['overall_counts']['A']} "
        f"B={metrics['overall_counts']['B']} "
        f"TIE={metrics['overall_counts']['TIE']} "
        f"total={metrics['overall_counts']['total']}"
    )
    log.phase_done(extra="html+json")
    log.info("Stage10 summary")
    for d in dataset_rows:
        name = str(d.get("name", "dataset"))
        rows = int(d.get("rows", 0))
        c = d.get("counts") if isinstance(d.get("counts"), dict) else {}
        log.info(
            f"  - {name}: rows={rows} A={int(c.get('A',0))} B={int(c.get('B',0))} "
            f"TIE={int(c.get('TIE',0))} total={int(c.get('total',0))}"
        )
    log.info(f"output={paths.eval_dir}")
    total_secs = int(max(0.0, time.monotonic() - run_started))
    mm, ss = divmod(total_secs, 60)
    hh, mm = divmod(mm, 60)
    log.info(f"total_elapsed={hh:02d}:{mm:02d}:{ss:02d}")
    log.info(f"evaluate: wrote {paths.eval_dir}")


if __name__ == "__main__":
    main()
