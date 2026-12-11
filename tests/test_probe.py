"""Splitting the probe output into sections, on real and on damaged outputs."""

from collections.abc import Callable
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from convinstallerpy.machine.probe import (
    PROBE_SCRIPT_NAME,
    ProbeSection,
    parse_probe_output,
    probe_script_text,
    write_probe_script,
)

MACHINES: Path = Path(__file__).parent / "fixtures" / "machines"
ALL_MACHINES: list[str] = sorted(path.stem for path in MACHINES.glob("*.txt"))
"""Stems of every recorded probe output."""


# Every recorded output parses into the sections of the script that made it.
@pytest.mark.parametrize("stem", ALL_MACHINES)
def test_recorded_outputs_parse(
    stem: str, machine_output: Callable[[str], str]
) -> None:
    text: str = machine_output(stem)
    sections: dict[str, ProbeSection] = parse_probe_output(text)
    assert len(sections) == text.count("\n===== ") + text.startswith("===== ")
    assert sections["os_release"].ok
    assert "ID=ubuntu" in sections["os_release"].output
    assert sections["os_release"].command == "cat /etc/os-release"


# A missing command is not ok, whatever its exit code says: the first probe
# version gave "[exit 0]" for a missing cmake behind "| head".
def test_missing_command_hidden_by_pipe(machine_output: Callable[[str], str]) -> None:
    sections: dict[str, ProbeSection] = parse_probe_output(
        machine_output("aicloud_login")
    )
    cmake: ProbeSection = sections["cmake"]
    assert cmake.exit_code == 0
    assert not cmake.ok


def test_section_fields(machine_output: Callable[[str], str]) -> None:
    sections: dict[str, ProbeSection] = parse_probe_output(
        machine_output("biocloud_login")
    )
    apptainer: ProbeSection = sections["apptainer"]
    assert apptainer.ok
    assert apptainer.exit_code == 0
    assert apptainer.output == "apptainer version 1.5.5"
    # The module system section has no command and no exit line.
    module_system: ProbeSection = sections["module_system"]
    assert module_system.command == ""
    assert module_system.exit_code is None
    assert "LMOD_CMD=" in module_system.output


def test_last_section_drops_finish_comment() -> None:
    text: str = (
        "# header\n\n===== git\n$ git --version\ngit 2.43.0\n[exit 0]\n\n# finished\n"
    )
    sections: dict[str, ProbeSection] = parse_probe_output(text)
    assert sections == {"git": ProbeSection("git", "git --version", "git 2.43.0", 0)}


# A damaged or foreign file gives fewer sections, never an exception.
@given(st.text())
def test_any_text_parses(text: str) -> None:
    sections: dict[str, ProbeSection] = parse_probe_output(text)
    assert all(isinstance(section, ProbeSection) for section in sections.values())


def test_probe_script_is_shipped(tmp_path: Path) -> None:
    text: str = probe_script_text()
    assert text.startswith("#!/usr/bin/bash -l")
    assert "sudo" not in text
    path: Path = write_probe_script(tmp_path)
    assert path.name == PROBE_SCRIPT_NAME
    assert path.stat().st_mode & 0o111
