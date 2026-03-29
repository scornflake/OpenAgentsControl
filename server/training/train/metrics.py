"""Deterministic evaluation metrics: ROUGE and BERTScore.

Both are computed from (gold, generated) string pairs extracted from the
generation results produced by generate_batch.py.

ROUGE uses the ``rouge-score`` package (pure Python, no model download).
BERTScore uses the ``bert-score`` package; the default model is roberta-large
(~500 MB download on first use). Override via the ``model_type`` parameter or
the ``--bertscore-model`` CLI flag in evaluate.py.
"""

from __future__ import annotations

from typing import Any


def compute_rouge_for_pairs(
    pairs: list[tuple[str, str]],
) -> dict[str, float]:
    """Compute mean ROUGE-1/2/L F1 over (gold, generated) pairs.

    Returns {"rouge1": float, "rouge2": float, "rougeL": float}.
    Skips pairs where both gold and generated are empty.
    """
    from rouge_score import rouge_scorer as rs_mod

    scorer = rs_mod.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
    totals: dict[str, float] = {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}
    n = 0
    for gold, generated in pairs:
        if not gold.strip() and not generated.strip():
            continue
        scores = scorer.score(gold, generated)
        totals["rouge1"] += scores["rouge1"].fmeasure
        totals["rouge2"] += scores["rouge2"].fmeasure
        totals["rougeL"] += scores["rougeL"].fmeasure
        n += 1
    if n == 0:
        return {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}
    return {k: round(v / n, 4) for k, v in totals.items()}


def compute_bertscore_for_pairs(
    pairs: list[tuple[str, str]],
    *,
    model_type: str = "roberta-large",
    device: str | None = None,
    batch_size: int = 64,
) -> dict[str, float]:
    """Compute mean BERTScore precision/recall/F1 over (gold, generated) pairs.

    Returns {"precision": float, "recall": float, "f1": float}.
    The first call downloads the model (~500 MB for roberta-large) if not cached.
    """
    import bert_score

    refs = [gold for gold, _ in pairs]
    cands = [generated for _, generated in pairs]

    kwargs: dict[str, Any] = {
        "model_type": model_type,
        "batch_size": batch_size,
        "verbose": False,
        "rescale_with_baseline": False,
    }
    if device is not None:
        kwargs["device"] = device

    P, R, F1 = bert_score.score(cands, refs, **kwargs)
    return {
        "precision": round(float(P.mean().item()), 4),
        "recall": round(float(R.mean().item()), 4),
        "f1": round(float(F1.mean().item()), 4),
    }


def compute_metrics_for_generation_results(
    results: list[dict[str, Any]],
    *,
    bertscore_model: str = "roberta-large",
    bertscore_device: str | None = None,
    bertscore_batch_size: int = 64,
    log_fn: Any = None,
) -> dict[str, Any]:
    """Compute ROUGE and BERTScore from a generation results list.

    Each item should have "gold" and "generated" string fields (as produced by
    generate_batch.py). Returns {"rouge": {...}, "bertscore": {...}}.
    If BERTScore fails (e.g. model unavailable), the bertscore entry will
    contain an "error" key instead of scores.
    """
    pairs: list[tuple[str, str]] = [
        (str(r.get("gold", "")), str(r.get("generated", "")))
        for r in results
        if isinstance(r, dict)
    ]

    if not pairs:
        return {
            "rouge": {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0},
            "bertscore": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
        }

    if log_fn is not None:
        log_fn(f"metrics: computing ROUGE over {len(pairs)} pairs")
    rouge = compute_rouge_for_pairs(pairs)

    bertscore: dict[str, Any]
    try:
        if log_fn is not None:
            log_fn(f"metrics: computing BERTScore (model={bertscore_model}) over {len(pairs)} pairs")
        bertscore = compute_bertscore_for_pairs(
            pairs,
            model_type=bertscore_model,
            device=bertscore_device,
            batch_size=bertscore_batch_size,
        )
    except Exception as exc:
        err = str(exc)
        if log_fn is not None:
            log_fn(f"metrics: BERTScore failed ({err}); skipping")
        bertscore = {"error": err}

    return {"rouge": rouge, "bertscore": bertscore}
