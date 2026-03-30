"""Tests for training.data.dataset_config — configuration.yaml loader."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import yaml

from training.data.data_preparation_layout import resolve_audit_jsonl_path
from training.data.dataset_config import (
    APPROACH_MULTI_TURN,
    APPROACH_SUMMARIZE,
    VALID_APPROACHES,
    DatasetConfigError,
    get_drop_short_gold_min_chars,
    load_dataset_config,
    validate_dataset_config,
)

# Minimal valid config dict for reuse in tests.
_VALID_BASE: dict = {
    "schema_version": 2,
    "approach": "multi-turn",
    "experiment": "test",
    "provider": "openai_compat",
    "generation": {"temperature": 0.1},
    "system_prompt_file": "config/prompts/select_answer_system.txt",
    "user_prompt_file": "config/prompts/select_answer_user.txt",
    "input": "data/datasets/tickets.ndjson",
    "agent_ids_config": "config/zendesk_author_ids.yaml",
}


def _write_yaml(d: dict) -> Path:
    """Write *d* to a temp file and return its path."""
    fd = tempfile.NamedTemporaryFile(
        mode="w", suffix=".yaml", delete=False, encoding="utf-8"
    )
    yaml.dump(d, fd, allow_unicode=True)
    fd.close()
    return Path(fd.name)


class ValidApproachTests(unittest.TestCase):
    def test_valid_approaches_enum(self) -> None:
        self.assertIn(APPROACH_MULTI_TURN, VALID_APPROACHES)
        self.assertIn(APPROACH_SUMMARIZE, VALID_APPROACHES)
        self.assertEqual(len(VALID_APPROACHES), 2)

    def test_multi_turn_accepted(self) -> None:
        cfg = dict(_VALID_BASE, approach="multi-turn")
        validate_dataset_config(cfg)  # no exception

    def test_summarize_accepted(self) -> None:
        cfg = dict(_VALID_BASE, approach="summarize")
        validate_dataset_config(cfg)  # no exception

    def test_invalid_approach_rejected(self) -> None:
        cfg = dict(_VALID_BASE, approach="full-thread")
        with self.assertRaises(DatasetConfigError) as ctx:
            validate_dataset_config(cfg)
        self.assertIn("approach", str(ctx.exception))

    def test_empty_approach_rejected(self) -> None:
        cfg = dict(_VALID_BASE, approach="")
        with self.assertRaises(DatasetConfigError):
            validate_dataset_config(cfg)

    def test_approaches_parametrized(self) -> None:
        for approach in ("multi-turn", "summarize"):
            with self.subTest(approach=approach):
                cfg = dict(_VALID_BASE, approach=approach)
                validate_dataset_config(cfg)  # must not raise


class MissingKeyTests(unittest.TestCase):
    def test_missing_approach_key(self) -> None:
        cfg = {k: v for k, v in _VALID_BASE.items() if k != "approach"}
        with self.assertRaises(DatasetConfigError) as ctx:
            validate_dataset_config(cfg)
        self.assertIn("approach", str(ctx.exception))

    def test_missing_schema_version(self) -> None:
        cfg = {k: v for k, v in _VALID_BASE.items() if k != "schema_version"}
        with self.assertRaises(DatasetConfigError):
            validate_dataset_config(cfg)

    def test_wrong_schema_version(self) -> None:
        cfg = dict(_VALID_BASE, schema_version=1)
        with self.assertRaises(DatasetConfigError) as ctx:
            validate_dataset_config(cfg)
        self.assertIn("schema_version", str(ctx.exception))

    def test_missing_experiment(self) -> None:
        cfg = {k: v for k, v in _VALID_BASE.items() if k != "experiment"}
        with self.assertRaises(DatasetConfigError):
            validate_dataset_config(cfg)


class LoadDatasetConfigTests(unittest.TestCase):
    def test_load_valid_multi_turn(self) -> None:
        path = _write_yaml(dict(_VALID_BASE, approach="multi-turn"))
        cfg = load_dataset_config(path)
        self.assertEqual(cfg["approach"], "multi-turn")
        self.assertEqual(cfg["schema_version"], 2)

    def test_load_valid_summarize(self) -> None:
        path = _write_yaml(dict(_VALID_BASE, approach="summarize"))
        cfg = load_dataset_config(path)
        self.assertEqual(cfg["approach"], "summarize")

    def test_load_invalid_approach_raises(self) -> None:
        path = _write_yaml(dict(_VALID_BASE, approach="bad"))
        with self.assertRaises(DatasetConfigError):
            load_dataset_config(path)

    def test_load_non_mapping_raises(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False, encoding="utf-8"
        ) as f:
            f.write("- item1\n- item2\n")
            p = Path(f.name)
        with self.assertRaises(DatasetConfigError):
            load_dataset_config(p)

    def test_load_missing_file_raises_system_exit(self) -> None:
        with self.assertRaises(SystemExit):
            load_dataset_config(Path("/nonexistent/path.yaml"))

    def test_fixture_valid_multi_turn(self) -> None:
        fixture = Path(__file__).parent / "assets" / "config" / "valid_multi_turn.yaml"
        cfg = load_dataset_config(fixture)
        self.assertEqual(cfg["approach"], "multi-turn")

    def test_fixture_valid_summarize(self) -> None:
        fixture = Path(__file__).parent / "assets" / "config" / "valid_summarize.yaml"
        cfg = load_dataset_config(fixture)
        self.assertEqual(cfg["approach"], "summarize")

    def test_fixture_invalid_bad_approach(self) -> None:
        fixture = Path(__file__).parent / "assets" / "config" / "invalid_bad_approach.yaml"
        with self.assertRaises(DatasetConfigError):
            load_dataset_config(fixture)

    def test_fixture_invalid_missing_approach(self) -> None:
        fixture = Path(__file__).parent / "assets" / "config" / "invalid_missing_approach.yaml"
        with self.assertRaises(DatasetConfigError):
            load_dataset_config(fixture)


class OldShapeNewShapeTests(unittest.TestCase):
    """Test that old answer_selection.yaml shape maps to new configuration.yaml shape."""

    def _old_shape(self) -> dict:
        return {
            "schema_version": 1,
            "experiment": "test-exp",
            "provider": "openai_compat",
            "generation": {"temperature": 0.1},
            "system_prompt_file": "select_answer_system.txt",
            "user_prompt_file": "select_answer_user.txt",
            "input": "data/datasets/tickets.ndjson",
            "agent_ids_config": "config/zendesk_author_ids.yaml",
        }

    def _new_shape(self) -> dict:
        return dict(self._old_shape(), schema_version=2, approach="multi-turn")

    def test_new_shape_validates(self) -> None:
        validate_dataset_config(self._new_shape())

    def test_old_shape_does_not_validate_as_new(self) -> None:
        with self.assertRaises(DatasetConfigError):
            validate_dataset_config(self._old_shape())

    def test_migration_adds_required_fields(self) -> None:
        old = self._old_shape()
        new = dict(old, schema_version=2, approach="multi-turn")
        validate_dataset_config(new)  # must not raise
        self.assertEqual(new["approach"], "multi-turn")
        self.assertEqual(new["schema_version"], 2)


class ResolveAuditJsonlPathTests(unittest.TestCase):
    def test_prefers_stage_2_audit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            primary = d / "stage_2_audit.jsonl"
            primary.write_text("{}\n", encoding="utf-8")
            (d / "answers.jsonl").write_text("{}\n", encoding="utf-8")
            self.assertEqual(resolve_audit_jsonl_path(d, tool_name="test"), primary.resolve())

    def test_legacy_answers_only_exits(self) -> None:
        """Legacy filename alone is not read; user must rename to stage_2_audit.jsonl."""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "answers.jsonl").write_text("{}\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                resolve_audit_jsonl_path(d, tool_name="test")

    def test_neither_exits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            with self.assertRaises(SystemExit):
                resolve_audit_jsonl_path(d, tool_name="test")


class DropShortGoldTests(unittest.TestCase):
    def test_default_is_50(self) -> None:
        self.assertEqual(get_drop_short_gold_min_chars({}), 50)

    def test_custom_value(self) -> None:
        self.assertEqual(get_drop_short_gold_min_chars({"drop_short_gold_min_chars": 100}), 100)

    def test_zero_means_disabled(self) -> None:
        self.assertEqual(get_drop_short_gold_min_chars({"drop_short_gold_min_chars": 0}), 0)

    def test_negative_defaults(self) -> None:
        self.assertEqual(get_drop_short_gold_min_chars({"drop_short_gold_min_chars": -1}), 50)


if __name__ == "__main__":
    unittest.main()
