"""YAML-backed config types for declarative body stripping (schema v2)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Pattern

import yaml

from training.zendesk.fields_config import ProjectionError


@dataclass(frozen=True)
class SignatureStripConfig:
    enabled: bool
    delimiter_line: str
    min_prefix_chars: int
    delimiter_in_last_line_fraction: float
    max_lines_after_delimiter: int
    company_line_substrings: tuple[str, ...]
    tail_name_company_enabled: bool
    tail_regards_comma_company_enabled: bool


@dataclass(frozen=True)
class ViolationsConfig:
    tail_lines_salutation: int
    tail_lines_footer: int
    bad_star_marketing_regex: Pattern[str]
    social_host_regex: Pattern[str]
    max_short_footer_line: int


@dataclass(frozen=True)
class PipelineConfig:
    max_rounds: int
    marketing_star_bad_regex: Pattern[str]
    line_start_markers: tuple[str, ...]
    line_start_in_last_n_lines: int
    substring_markers: tuple[str, ...]
    """Cut from match index to EOF when match lies in the footer substring window (last N lines)."""
    footer_substring_last_lines: int


@dataclass(frozen=True)
class BodyStripConfig:
    schema_version: int
    enabled: bool
    signature: SignatureStripConfig
    pipeline: PipelineConfig
    violations: ViolationsConfig


def load_body_strip_config(path: Path) -> BodyStripConfig:
    raw_text = path.read_text(encoding="utf-8")
    doc = yaml.safe_load(raw_text)
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: root must be a mapping")

    sv = doc.get("schema_version", 2)
    if sv != 2:
        raise ProjectionError(f"body strip config {path}: schema_version must be 2")

    enabled = doc.get("enabled", True)
    if not isinstance(enabled, bool):
        raise ProjectionError(f"body strip config {path}: enabled must be a boolean")

    sig = _parse_signature(doc.get("signature") or {}, path)
    pipe = _parse_pipeline(doc.get("pipeline") or {}, path)
    viol = _parse_violations(doc.get("violations") or {}, path)

    return BodyStripConfig(schema_version=sv, enabled=enabled, signature=sig, pipeline=pipe, violations=viol)


def _parse_signature(doc: object, path: Path) -> SignatureStripConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: signature must be a mapping")
    en = doc.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(f"body strip config {path}: signature.enabled must be a boolean")
    delim = doc.get("delimiter_line", "--")
    if not isinstance(delim, str) or not delim.strip():
        raise ProjectionError(f"body strip config {path}: signature.delimiter_line must be a non-empty string")

    min_pre = doc.get("min_prefix_chars", 30)
    if not isinstance(min_pre, int) or min_pre < 0:
        raise ProjectionError(f"body strip config {path}: signature.min_prefix_chars must be a non-negative integer")

    frac = doc.get("delimiter_in_last_line_fraction", 0.4)
    if not isinstance(frac, (int, float)) or not (0 < float(frac) <= 1):
        raise ProjectionError(
            f"body strip config {path}: signature.delimiter_in_last_line_fraction must be in (0, 1]"
        )

    max_after = doc.get("max_lines_after_delimiter", 40)
    if not isinstance(max_after, int) or max_after < 1:
        raise ProjectionError(
            f"body strip config {path}: signature.max_lines_after_delimiter must be a positive integer"
        )

    raw_co = doc.get("company_line_substrings")
    if raw_co is None:
        co: tuple[str, ...] = ()
    elif isinstance(raw_co, list) and all(isinstance(x, str) for x in raw_co):
        co = tuple(raw_co)
    else:
        raise ProjectionError(f"body strip config {path}: signature.company_line_substrings must be a list of strings")

    tail_en = doc.get("tail_name_company_enabled", True)
    if not isinstance(tail_en, bool):
        raise ProjectionError(f"body strip config {path}: signature.tail_name_company_enabled must be a boolean")

    tail_rc = doc.get("tail_regards_comma_company_enabled", True)
    if not isinstance(tail_rc, bool):
        raise ProjectionError(
            f"body strip config {path}: signature.tail_regards_comma_company_enabled must be a boolean"
        )

    return SignatureStripConfig(
        enabled=en,
        delimiter_line=delim,
        min_prefix_chars=min_pre,
        delimiter_in_last_line_fraction=float(frac),
        max_lines_after_delimiter=max_after,
        company_line_substrings=co,
        tail_name_company_enabled=tail_en,
        tail_regards_comma_company_enabled=tail_rc,
    )


def _compile_pat(raw: object, field: str, path: Path) -> Pattern[str]:
    if not isinstance(raw, str) or not raw.strip():
        raise ProjectionError(f"body strip config {path}: {field} must be a non-empty regex string")
    try:
        return re.compile(raw)
    except re.error as e:
        raise ProjectionError(f"body strip config {path}: {field} invalid regex: {e}") from e


def _parse_pipeline(doc: object, path: Path) -> PipelineConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: pipeline must be a mapping")

    mr = doc.get("max_rounds", 8)
    if not isinstance(mr, int) or mr < 1:
        raise ProjectionError(f"body strip config {path}: pipeline.max_rounds must be a positive integer")

    mstar = _compile_pat(
        doc.get("marketing_star_bad_regex", ""),
        "pipeline.marketing_star_bad_regex",
        path,
    )

    ls_raw = doc.get("line_start_markers")
    if ls_raw is None:
        ls_mk: tuple[str, ...] = ()
    elif isinstance(ls_raw, list) and all(isinstance(x, str) and x for x in ls_raw):
        ls_mk = tuple(ls_raw)
    else:
        raise ProjectionError(f"body strip config {path}: pipeline.line_start_markers must be a list of non-empty strings")

    ls_n = doc.get("line_start_in_last_n_lines", 6)
    if not isinstance(ls_n, int) or ls_n < 1:
        raise ProjectionError(
            f"body strip config {path}: pipeline.line_start_in_last_n_lines must be a positive integer"
        )

    sub_raw = doc.get("substring_markers")
    if sub_raw is None:
        sub: tuple[str, ...] = ()
    elif isinstance(sub_raw, list) and all(isinstance(x, str) and x for x in sub_raw):
        sub = tuple(sub_raw)
    else:
        raise ProjectionError(f"body strip config {path}: pipeline.substring_markers must be a list of non-empty strings")

    fsl = doc.get("footer_substring_last_lines", 8)
    if not isinstance(fsl, int) or fsl < 1:
        raise ProjectionError(
            f"body strip config {path}: pipeline.footer_substring_last_lines must be a positive integer"
        )

    return PipelineConfig(
        max_rounds=mr,
        marketing_star_bad_regex=mstar,
        line_start_markers=ls_mk,
        line_start_in_last_n_lines=ls_n,
        substring_markers=sub,
        footer_substring_last_lines=fsl,
    )


def _parse_violations(doc: object, path: Path) -> ViolationsConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: violations must be a mapping")

    ts = doc.get("tail_lines_salutation", 12)
    if not isinstance(ts, int) or ts < 1:
        raise ProjectionError(f"body strip config {path}: violations.tail_lines_salutation must be a positive integer")

    tf = doc.get("tail_lines_footer", 8)
    if not isinstance(tf, int) or tf < 1:
        raise ProjectionError(f"body strip config {path}: violations.tail_lines_footer must be a positive integer")

    bad = _compile_pat(
        doc.get("bad_star_marketing_regex", ""),
        "violations.bad_star_marketing_regex",
        path,
    )
    soc = _compile_pat(
        doc.get("social_host_regex", ""),
        "violations.social_host_regex",
        path,
    )

    msl = doc.get("max_short_footer_line", 220)
    if not isinstance(msl, int) or msl < 1:
        raise ProjectionError(
            f"body strip config {path}: violations.max_short_footer_line must be a positive integer"
        )

    return ViolationsConfig(
        tail_lines_salutation=ts,
        tail_lines_footer=tf,
        bad_star_marketing_regex=bad,
        social_host_regex=soc,
        max_short_footer_line=msl,
    )
