"""Smoke tests for the initial package skeleton."""

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO

from gomoku import __version__
from gomoku.cli import main


class CliSmokeTest(unittest.TestCase):
    def test_version_is_not_empty(self) -> None:
        self.assertTrue(__version__)

    def test_main_returns_zero_and_prints_banner(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            result = main()
        self.assertEqual(result, 0)
        self.assertIn("Gomoku Lab", output.getvalue())


if __name__ == "__main__":
    unittest.main()
