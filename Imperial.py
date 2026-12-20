#!/usr/bin/env python3
"""Atalho de inicialização: python Imperial.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from imperial.main import main  # noqa: E402

if __name__ == "__main__":
    main()
