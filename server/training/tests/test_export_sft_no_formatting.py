"""Regression: export_sft must not import Zendesk body strip / normalizer."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path


class TestExportSftNoFormattingImports(unittest.TestCase):
    def test_export_sft_source_has_no_body_strip_import(self) -> None:
        path = Path(__file__).resolve().parents[1] / "data" / "export_sft.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    names.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module)
        self.assertNotIn("training.zendesk.body_strip", names)
        self.assertNotIn("training.ingest.normalize", names)


if __name__ == "__main__":
    unittest.main()
