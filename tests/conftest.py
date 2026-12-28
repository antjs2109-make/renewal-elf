from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from renewal_elf.demo import seed  # noqa: E402


@pytest.fixture
def elf_home(tmp_path: Path) -> Path:
    home = tmp_path / "elf-home"
    seed(home, with_samples=True)
    return home
