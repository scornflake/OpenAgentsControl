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
    footer_preserve_url_hosts: frozenset[str]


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
class BoilerplateStripConfig:
    """Zendesk web UI boilerplate removed after diagnostics (see strip_common).

    strip_reply_above_delimiter / reply_above_max_lines_below: see strip_reply_above_delimiter_block
    in strip_common (reply-above line + prefix removal; optional CC/dash peel below).
    """

    strip_followup_opener: bool
    strip_reply_above_delimiter: bool
    reply_above_max_lines_below: int


@dataclass(frozen=True)
class DiagnosticsStripConfig:
    """Optional pre-pass: SWB support exports and macOS crash pastes (see strip_diagnostics.py).

    ``drop_ticket_if_detected``: when True, Stage 2 omits entire tickets if diagnostic/crash
    detectors would strip something (see ``ticket_has_diagnostic_or_crash_noise`` in body_strip).
    """

    enabled: bool
    swb_support_bundle: bool
    swb_stacktrace_suffix: bool
    macos_crash_paste: bool
    fenced_ns_exception: bool
    strip_crash_subject: bool
    strip_csat_subject: bool
    drop_ticket_if_detected: bool


@dataclass(frozen=True)
class ReplyHeaderStripConfig:
    """Iterative removal of email ``On … wrote:`` tails (after normalize, before signature)."""

    enabled: bool
    max_rounds: int
    patterns: tuple[tuple[str, Pattern[str]], ...]


@dataclass(frozen=True)
class ForwardedStripConfig:
    """Strip Gmail-style ``---------- Forwarded message ---------`` routing headers (keep Subject + body)."""

    enabled: bool
    max_rounds: int


@dataclass(frozen=True)
class NoiseStripConfig:
    """Noise pattern stripping (stage-2 pre-pass).

    Removes automated system dumps, reseller boilerplate, and canned responses
    identified in the noise analysis. Runs after normalize and diagnostics,
    before signature stripping.

    Patterns match extract_noise_details.py exactly.
    """

    enabled: bool
    # Drop patterns (entire message is noise, no training value)
    drop_canned_cancel: bool
    drop_eol_boilerplate: bool
    drop_swb_alert: bool
    drop_stripe_notif: bool
    drop_crash_trace: bool
    drop_paddle_bot: bool
    drop_paddle_order_fwd: bool
    # Extract patterns (keep useful content, strip noise)
    strip_conv_id: bool
    strip_paddle_forward: bool
    strip_zendesk_merge: bool
    # Suffix strips (easy patterns)
    strip_paddle_footer: bool
    strip_bing_translate: bool
    # New patterns for email headers and Paddle metadata
    strip_email_headers: bool
    strip_paddle_metadata: bool


@dataclass(frozen=True)
class BodyStripConfig:
    schema_version: int
    enabled: bool
    signature: SignatureStripConfig
    pipeline: PipelineConfig
    violations: ViolationsConfig
    diagnostics: DiagnosticsStripConfig
    boilerplate: BoilerplateStripConfig
    reply_header: ReplyHeaderStripConfig
    forwarded_strip: ForwardedStripConfig
    noise: NoiseStripConfig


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
    diag = _parse_diagnostics(doc.get("diagnostics"), path)
    boil = _parse_boilerplate(doc.get("boilerplate"), path)
    rh = _parse_reply_header_strip(doc.get("reply_header_strip"), path)
    fwd = _parse_forwarded_strip(doc.get("forwarded_strip"), path)
    noise = _parse_noise(doc.get("noise"), path)

    return BodyStripConfig(
        schema_version=sv,
        enabled=enabled,
        signature=sig,
        pipeline=pipe,
        violations=viol,
        diagnostics=diag,
        boilerplate=boil,
        reply_header=rh,
        forwarded_strip=fwd,
        noise=noise,
    )


def _parse_signature(doc: object, path: Path) -> SignatureStripConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: signature must be a mapping")
    en = doc.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(
            f"body strip config {path}: signature.enabled must be a boolean"
        )
    delim = doc.get("delimiter_line", "--")
    if not isinstance(delim, str) or not delim.strip():
        raise ProjectionError(
            f"body strip config {path}: signature.delimiter_line must be a non-empty string"
        )

    min_pre = doc.get("min_prefix_chars", 30)
    if not isinstance(min_pre, int) or min_pre < 0:
        raise ProjectionError(
            f"body strip config {path}: signature.min_prefix_chars must be a non-negative integer"
        )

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
        raise ProjectionError(
            f"body strip config {path}: signature.company_line_substrings must be a list of strings"
        )

    tail_en = doc.get("tail_name_company_enabled", True)
    if not isinstance(tail_en, bool):
        raise ProjectionError(
            f"body strip config {path}: signature.tail_name_company_enabled must be a boolean"
        )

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
        raise ProjectionError(
            f"body strip config {path}: {field} must be a non-empty regex string"
        )
    try:
        return re.compile(raw)
    except re.error as e:
        raise ProjectionError(
            f"body strip config {path}: {field} invalid regex: {e}"
        ) from e


def _parse_pipeline(doc: object, path: Path) -> PipelineConfig:
    if not isinstance(doc, dict):
        raise ProjectionError(f"body strip config {path}: pipeline must be a mapping")

    mr = doc.get("max_rounds", 8)
    if not isinstance(mr, int) or mr < 1:
        raise ProjectionError(
            f"body strip config {path}: pipeline.max_rounds must be a positive integer"
        )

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
        raise ProjectionError(
            f"body strip config {path}: pipeline.line_start_markers must be a list of non-empty strings"
        )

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
        raise ProjectionError(
            f"body strip config {path}: pipeline.substring_markers must be a list of non-empty strings"
        )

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
        raise ProjectionError(
            f"body strip config {path}: violations.tail_lines_salutation must be a positive integer"
        )

    tf = doc.get("tail_lines_footer", 8)
    if not isinstance(tf, int) or tf < 1:
        raise ProjectionError(
            f"body strip config {path}: violations.tail_lines_footer must be a positive integer"
        )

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

    raw_hosts = doc.get("footer_preserve_url_hosts")
    if raw_hosts is None:
        preserved_hosts: frozenset[str] = frozenset()
    elif not isinstance(raw_hosts, list):
        raise ProjectionError(
            f"body strip config {path}: violations.footer_preserve_url_hosts must be a list of strings or omitted"
        )
    else:
        norm_hosts: list[str] = []
        for i, item in enumerate(raw_hosts):
            if not isinstance(item, str) or not item.strip():
                raise ProjectionError(
                    f"body strip config {path}: violations.footer_preserve_url_hosts[{i}] must be a non-empty string"
                )
            norm_hosts.append(item.strip().lstrip(".").lower())
        preserved_hosts = frozenset(norm_hosts)

    return ViolationsConfig(
        tail_lines_salutation=ts,
        tail_lines_footer=tf,
        bad_star_marketing_regex=bad,
        social_host_regex=soc,
        max_short_footer_line=msl,
        footer_preserve_url_hosts=preserved_hosts,
    )


def _parse_diagnostics(raw: object, path: Path) -> DiagnosticsStripConfig:
    """Missing key → all detectors on (see zendesk_body_strip.yaml)."""
    if raw is None:
        return DiagnosticsStripConfig(
            enabled=True,
            swb_support_bundle=True,
            swb_stacktrace_suffix=True,
            macos_crash_paste=True,
            fenced_ns_exception=True,
            strip_crash_subject=True,
            strip_csat_subject=True,
            drop_ticket_if_detected=True,
        )
    if not isinstance(raw, dict):
        raise ProjectionError(
            f"body strip config {path}: diagnostics must be a mapping or omitted"
        )

    en = raw.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(
            f"body strip config {path}: diagnostics.enabled must be a boolean"
        )

    def _bool(key: str, default: bool = True) -> bool:
        v = raw.get(key, default)
        if not isinstance(v, bool):
            raise ProjectionError(
                f"body strip config {path}: diagnostics.{key} must be a boolean"
            )
        return v

    drop_td = raw.get("drop_ticket_if_detected", True)
    if not isinstance(drop_td, bool):
        raise ProjectionError(
            f"body strip config {path}: diagnostics.drop_ticket_if_detected must be a boolean"
        )

    return DiagnosticsStripConfig(
        enabled=en,
        swb_support_bundle=_bool("swb_support_bundle", True),
        swb_stacktrace_suffix=_bool("swb_stacktrace_suffix", True),
        macos_crash_paste=_bool("macos_crash_paste", True),
        fenced_ns_exception=_bool("fenced_ns_exception", True),
        strip_crash_subject=_bool("strip_crash_subject", True),
        strip_csat_subject=_bool("strip_csat_subject", True),
        drop_ticket_if_detected=drop_td,
    )


def _parse_boilerplate(raw: object, path: Path) -> BoilerplateStripConfig:
    """Missing key → strip follow-up opener on (see zendesk_body_strip.yaml)."""
    if raw is None:
        return BoilerplateStripConfig(
            strip_followup_opener=True,
            strip_reply_above_delimiter=True,
            reply_above_max_lines_below=12,
        )
    if not isinstance(raw, dict):
        raise ProjectionError(
            f"body strip config {path}: boilerplate must be a mapping or omitted"
        )
    v = raw.get("strip_followup_opener", True)
    if not isinstance(v, bool):
        raise ProjectionError(
            f"body strip config {path}: boilerplate.strip_followup_opener must be a boolean"
        )
    ra = raw.get("strip_reply_above_delimiter", True)
    if not isinstance(ra, bool):
        raise ProjectionError(
            f"body strip config {path}: boilerplate.strip_reply_above_delimiter must be a boolean"
        )
    mlb = raw.get("reply_above_max_lines_below", 12)
    if not isinstance(mlb, int) or mlb < 0:
        raise ProjectionError(
            f"body strip config {path}: boilerplate.reply_above_max_lines_below must be a non-negative integer"
        )
    return BoilerplateStripConfig(
        strip_followup_opener=v,
        strip_reply_above_delimiter=ra,
        reply_above_max_lines_below=mlb,
    )


def _parse_reply_header_strip(raw: object, path: Path) -> ReplyHeaderStripConfig:
    """Missing section → disabled (older YAML without reply_header_strip)."""
    if raw is None:
        return ReplyHeaderStripConfig(enabled=False, max_rounds=12, patterns=())
    if not isinstance(raw, dict):
        raise ProjectionError(
            f"body strip config {path}: reply_header_strip must be a mapping or omitted"
        )

    en = raw.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(
            f"body strip config {path}: reply_header_strip.enabled must be a boolean"
        )

    mr = raw.get("max_rounds", 12)
    if not isinstance(mr, int) or mr < 1:
        raise ProjectionError(
            f"body strip config {path}: reply_header_strip.max_rounds must be a positive integer"
        )

    plist = raw.get("patterns")
    if plist is None:
        return ReplyHeaderStripConfig(enabled=en, max_rounds=mr, patterns=())
    if not isinstance(plist, list):
        raise ProjectionError(
            f"body strip config {path}: reply_header_strip.patterns must be a list or omitted"
        )

    out: list[tuple[str, Pattern[str]]] = []
    for i, p in enumerate(plist):
        if not isinstance(p, dict):
            raise ProjectionError(
                f"body strip config {path}: reply_header_strip.patterns[{i}] must be a mapping"
            )
        pid = p.get("id")
        raws = p.get("regex")
        if not isinstance(pid, str) or not pid.strip():
            raise ProjectionError(
                f"body strip config {path}: reply_header_strip.patterns[{i}].id must be a non-empty string"
            )
        pat = _compile_pat(raws, f"reply_header_strip.patterns[{i}].regex", path)
        out.append((pid.strip(), pat))

    return ReplyHeaderStripConfig(enabled=en, max_rounds=mr, patterns=tuple(out))


def _parse_forwarded_strip(raw: object, path: Path) -> ForwardedStripConfig:
    """Missing section → disabled (older YAML without forwarded_strip)."""
    if raw is None:
        return ForwardedStripConfig(enabled=False, max_rounds=4)
    if not isinstance(raw, dict):
        raise ProjectionError(
            f"body strip config {path}: forwarded_strip must be a mapping or omitted"
        )

    en = raw.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(
            f"body strip config {path}: forwarded_strip.enabled must be a boolean"
        )

    mr = raw.get("max_rounds", 4)
    if not isinstance(mr, int) or mr < 1:
        raise ProjectionError(
            f"body strip config {path}: forwarded_strip.max_rounds must be a positive integer"
        )

    return ForwardedStripConfig(enabled=en, max_rounds=mr)


def _parse_noise(raw: object, path: Path) -> NoiseStripConfig:
    """Missing section → all noise stripping disabled (see zendesk_body_strip.yaml)."""
    if raw is None:
        return NoiseStripConfig(
            enabled=False,
            drop_canned_cancel=False,
            drop_eol_boilerplate=False,
            drop_swb_alert=False,
            drop_stripe_notif=False,
            drop_crash_trace=False,
            drop_paddle_bot=False,
            drop_paddle_order_fwd=False,
            strip_conv_id=False,
            strip_paddle_forward=False,
            strip_zendesk_merge=False,
            strip_paddle_footer=False,
            strip_bing_translate=False,
            strip_email_headers=False,
            strip_paddle_metadata=False,
        )
    if not isinstance(raw, dict):
        raise ProjectionError(
            f"body strip config {path}: noise must be a mapping or omitted"
        )

    en = raw.get("enabled", True)
    if not isinstance(en, bool):
        raise ProjectionError(
            f"body strip config {path}: noise.enabled must be a boolean"
        )

    def _bool(key: str, default: bool = True) -> bool:
        v = raw.get(key, default)
        if not isinstance(v, bool):
            raise ProjectionError(
                f"body strip config {path}: noise.{key} must be a boolean"
            )
        return v

    return NoiseStripConfig(
        enabled=en,
        drop_canned_cancel=_bool("drop_canned_cancel", True),
        drop_eol_boilerplate=_bool("drop_eol_boilerplate", True),
        drop_swb_alert=_bool("drop_swb_alert", True),
        drop_stripe_notif=_bool("drop_stripe_notif", True),
        drop_crash_trace=_bool("drop_crash_trace", True),
        drop_paddle_bot=_bool("drop_paddle_bot", True),
        drop_paddle_order_fwd=_bool("drop_paddle_order_fwd", True),
        strip_conv_id=_bool("strip_conv_id", True),
        strip_paddle_forward=_bool("strip_paddle_forward", True),
        strip_zendesk_merge=_bool("strip_zendesk_merge", True),
        strip_paddle_footer=_bool("strip_paddle_footer", True),
        strip_bing_translate=_bool("strip_bing_translate", True),
        strip_email_headers=_bool("strip_email_headers", True),
        strip_paddle_metadata=_bool("strip_paddle_metadata", True),
    )
