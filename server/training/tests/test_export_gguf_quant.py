"""Anchor tests for GGUF ``--quant`` labels (llama.cpp methods), distinct from SFT ``base_load_mode``."""

from __future__ import annotations

import unittest

from training.train.export_gguf import _QUANT_CHOICES, _QUANT_DEFAULT


class TestGgufQuantChoices(unittest.TestCase):
    def test_default_and_bf16_are_gguf_methods_not_sft_load_mode(self) -> None:
        # Regression: "bf16" here names an on-disk GGUF quantization method, not SFT base load.
        self.assertIn("bf16", _QUANT_CHOICES)
        self.assertIn("q8_0", _QUANT_CHOICES)
        self.assertEqual(_QUANT_DEFAULT, "q8_0")


if __name__ == "__main__":
    unittest.main()
