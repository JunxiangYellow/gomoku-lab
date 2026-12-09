"""Allow running the package with ``python -m gomoku``."""

from __future__ import annotations

from gomoku.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
