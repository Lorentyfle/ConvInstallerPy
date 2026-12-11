"""Shared test helpers: the recorded probe outputs of real machines."""

from collections.abc import Callable
from pathlib import Path

import pytest

MACHINES: Path = Path(__file__).parent / "fixtures" / "machines"
"""Probe outputs (collect_machine_info.sh) recorded on real machines.

- aicloud_login.txt, biocloud_login.txt, biocloud_node02.txt: first version of
  the probe (no pipefail, no MPI flavour sections), 2026-12-11.
- devvm.txt: current version, on the development VM (nvidia-smi without a
  driver).
"""


def _read_machine(stem: str) -> str:
    """Text of tests/fixtures/machines/<stem>.txt.

    Args:
        stem: File name without .txt, e.g. "aicloud_login".

    Returns:
        The recorded probe output.
    """
    text: str = (MACHINES / f"{stem}.txt").read_text(encoding="utf-8")
    return text


@pytest.fixture
def machine_output() -> Callable[[str], str]:
    """Reader of the recorded probe outputs, by file stem."""
    return _read_machine
