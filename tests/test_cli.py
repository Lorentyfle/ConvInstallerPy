"""The convinstaller command: same results as the API, clear errors."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from convinstallerpy.cli import main
from convinstallerpy.machine.assemble import assemble_profile
from convinstallerpy.machine.probe import PROBE_SCRIPT_NAME, probe_script_text
from convinstallerpy.machine.profile import Profile, read_profile

MACHINES: Path = Path(__file__).parent / "fixtures" / "machines"
"""Recorded probe outputs (see conftest.py)."""


def test_probe_script(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["probe-script", "--output", str(tmp_path)]) == 0
    script: Path = tmp_path / PROBE_SCRIPT_NAME
    assert script.read_text() == probe_script_text()
    assert script.stat().st_mode & 0o111
    assert "bash" in capsys.readouterr().out


def test_detect_matches_the_api(
    tmp_path: Path,
    machine_output: Callable[[str], str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    output: Path = tmp_path / "profile.toml"
    status: int = main(
        [
            "detect",
            "--from",
            str(MACHINES / "aicloud_login.txt"),
            "--preset",
            "aicloud",
            "--set",
            "host.admin_privileges=true",
            "--set",
            "host.os_id=ubuntu",
            "--output",
            str(output),
        ]
    )
    assert status == 0
    expected: Profile = assemble_profile(
        machine_output("aicloud_login"),
        preset="aicloud",
        overrides={"host.admin_privileges": True, "host.os_id": "ubuntu"},
    ).profile
    assert read_profile(output) == expected
    assert expected.sources["host.admin_privileges"] == "user"
    printed: str = capsys.readouterr().out
    assert "not yet checked" in printed
    assert "container.bind_dirs" in printed


def test_detect_keeps_an_edited_profile(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output: Path = tmp_path / "profile.toml"
    output.write_text("# edited by hand\n")
    arguments: list[str] = ["detect", "--preset", "biocloud", "--output", str(output)]
    assert main(arguments) == 1
    assert "--force" in capsys.readouterr().err
    assert output.read_text() == "# edited by hand\n"
    assert main([*arguments, "--force"]) == 0
    assert read_profile(output).name == "biocloud"


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["detect"], "--from"),
        (["detect", "--preset", "nowhere"], "unknown preset"),
        (["detect", "--preset", "biocloud", "--set", "host.cores"], "KEY=VALUE"),
        (["detect", "--preset", "biocloud", "--set", "host.nothing=1"], "unknown key"),
        (["detect", "--preset", "biocloud", "--set", "host.cores=many"], "host.cores"),
        (["generate", "zeopp", "--profile", "missing.toml"], "convinstaller detect"),
    ],
)
def test_input_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    arguments: list[str],
    message: str,
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(arguments) == 1
    error: str = capsys.readouterr().err
    assert error.startswith("convinstaller: error:")
    assert message in error
    assert "Traceback" not in error


def test_generate_after_detect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    detect: list[str] = ["detect", "--from", str(MACHINES / "biocloud_node02.txt")]
    assert main([*detect, "--preset", "biocloud"]) == 0
    assert main(["generate", "zeopp", "--output", "builds"]) == 0
    folder: Path = tmp_path / "builds" / "zeopp-0.3-apptainer"
    assert (folder / "zeopp.def").is_file()
    assert (folder / "build_job.sh").is_file()
    printed: str = capsys.readouterr().out
    assert "nothing is built yet" in printed
    assert "README.md" in printed


def test_installed_command() -> None:
    result: subprocess.CompletedProcess[str] = subprocess.run(
        ["convinstaller", "generate", "--help"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "zeopp" in result.stdout
