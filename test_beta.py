from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import beta_check


class BetaCheckTests(unittest.TestCase):
    def test_bundled_examples_and_negative_control(self):
        result = beta_check.check()
        self.assertTrue(result["passed"], result)
        self.assertEqual(result["checks"]["discrepancy"], "detected")
        self.assertEqual(list(result["checks"])[:-1], list(beta_check.EXAMPLES))

    def test_missing_examples_fail_without_exposing_paths(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(beta_check, "ROOT", Path(folder)):
            result = beta_check.check()
            self.assertFalse(result["passed"])
            self.assertEqual(result["checks"]["rain"], "FileNotFoundError")
            self.assertNotIn(folder, str(result))
