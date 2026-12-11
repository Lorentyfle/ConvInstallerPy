"""Presets and profile assembly: order of sources, conflicts, rules, user."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest

import convinstallerpy
from convinstallerpy.machine.assemble import (
    Assembly,
    Preset,
    assemble_profile,
    available_presets,
    load_preset,
)
from convinstallerpy.machine.profile import (
    Profile,
    ProfileError,
    read_profile,
    write_profile,
)

MACHINE_NAMES: re.Pattern[str] = re.compile(
    r"ai ?cloud|bio ?cloud|bio-node|lumi", re.IGNORECASE
)
"""Names of machines: never allowed in the Python code (CLAUDE.md)."""


def test_no_machine_named_in_the_code() -> None:
    package: Path = Path(convinstallerpy.__file__).parent
    offenders: list[str] = [
        f"{path.relative_to(package)}:{number}"
        for path in sorted(package.rglob("*.py"))
        for number, line in enumerate(path.read_text().splitlines(), start=1)
        if MACHINE_NAMES.search(line)
    ]
    assert offenders == []


def test_shipped_presets_load() -> None:
    names: list[str] = available_presets()
    assert names == ["aicloud", "biocloud", "lumi"]
    name: str
    for name in names:
        preset: Preset = load_preset(name)
        assert preset.name == name
        assert preset.values["scheduler.kind"] == "slurm"
        assert preset.unverified <= set(preset.values)


def test_aicloud_default_target_is_l40s() -> None:
    profile: Profile = assemble_profile(preset="aicloud").profile
    assert (profile.target.gpu.model, profile.target.gpu.arch) == ("L40S", "sm_89")
    assert profile.scheduler.gpu_gres == "gpu:l40s:1"
    assert profile.sources["target.gpu.arch"] == "preset:aicloud"
    assert profile.name == "aicloud"


def test_preset_and_login_probe(machine_output: Callable[[str], str]) -> None:
    assembly: Assembly = assemble_profile(
        probe_text=machine_output("biocloud_login"), preset="biocloud"
    )
    profile: Profile = assembly.profile
    # Host from the probe, target and scheduler choices from the preset.
    assert profile.host.runtimes.apptainer == "1.5.5"
    assert profile.sources["host.runtimes.apptainer"] == "detected"
    assert profile.host.runtimes.fakeroot == "yes"
    assert profile.target.gpu.arch == "sm_86"
    assert profile.scheduler.partition_build == "interactive"
    assert profile.scheduler.version == "26.05.5"
    assert assembly.conflicts == []
    assert assembly.unverified == []
    assert assembly.applied_rules == []


# A login node without GPU leaves the preset's target alone: absence is not a
# conflict.
# The same GPU as the preset's: the probe completes it (driver, CUDA).
def test_same_gpu_is_completed_by_the_probe() -> None:
    probe: str = (
        "===== nvidia_smi_query\n$ nvidia-smi --query-gpu=...\n"
        "name, compute_cap, driver_version, memory.total [MiB]\n"
        "NVIDIA L40S, 8.9, 560.35.03, 46068 MiB\n[exit 0]\n"
    )
    assembly: Assembly = assemble_profile(probe_text=probe, preset="aicloud")
    assert assembly.conflicts == []
    assert assembly.profile.target.gpu.driver_version == "560.35.03"
    assert assembly.profile.sources["target.gpu.driver_version"] == "detected"


def test_no_gpu_found_keeps_preset(machine_output: Callable[[str], str]) -> None:
    assembly: Assembly = assemble_profile(
        probe_text=machine_output("aicloud_login"), preset="aicloud"
    )
    assert assembly.profile.target.gpu.model == "L40S"
    assert assembly.conflicts == []


def test_conflicts_keep_preset_target_and_detected_host(tmp_path: Path) -> None:
    preset: Path = tmp_path / "mine.toml"
    preset.write_text(
        'name = "mine"\n[host]\nos_version = "22.04"\n'
        '[target.gpu]\nvendor = "nvidia"\narch = "sm_89"\n'
    )
    probe: str = (
        '===== os_release\n$ cat /etc/os-release\nID=ubuntu\nVERSION_ID="24.04"\n'
        "[exit 0]\n\n===== nvidia_smi_query\n$ nvidia-smi --query-gpu=...\n"
        "name, compute_cap, driver_version, memory.total [MiB]\n"
        "NVIDIA A40, 8.6, 560.35.03, 46068 MiB\n[exit 0]\n"
    )
    assembly: Assembly = assemble_profile(probe_text=probe, preset=preset)
    profile: Profile = assembly.profile
    assert profile.target.gpu.arch == "sm_89"  # target: preset kept
    assert profile.host.os_version == "24.04"  # host: probe kept
    assert len(assembly.conflicts) == 2  # os_version, target GPU
    assert any("kept the preset's GPU" in c for c in assembly.conflicts)
    # Nothing of the A40 is mixed into the preset's GPU.
    assert profile.target.gpu.model == ""
    assert profile.target.gpu.driver_version == ""
    assert profile.name == "mine"


def test_rules_apply_but_never_over_the_user() -> None:
    assembly: Assembly = assemble_profile(preset="lumi")
    assert "rocm-6.4.2-lld-segfault" in assembly.applied_rules
    assert assembly.profile.build.linker == "bfd"
    assert assembly.profile.sources["build.linker"] == (
        "known-issue:rocm-6.4.2-lld-segfault"
    )
    assert "target.gpu.runtime_version" in assembly.unverified
    user: Assembly = assemble_profile(preset="lumi", overrides={"build.linker": "gold"})
    assert user.profile.build.linker == "gold"
    assert user.profile.sources["build.linker"] == "user"


def test_user_inputs() -> None:
    profile: Profile = assemble_profile(
        overrides={"host.admin_privileges": True, "name": "laptop"}
    ).profile
    assert profile.host.admin_privileges is True
    assert profile.sources["host.admin_privileges"] == "user"
    assert profile.name == "laptop"
    with pytest.raises(ProfileError, match="unknown key host.admin"):
        assemble_profile(overrides={"host.admin": True})
    with pytest.raises(ProfileError, match="expected bool"):
        assemble_profile(overrides={"host.admin_privileges": "yes"})


def test_assembled_profile_round_trips(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = assemble_profile(
        probe_text=machine_output("biocloud_node02"), preset="biocloud"
    ).profile
    path: Path = tmp_path / "biocloud.toml"
    write_profile(profile, path)
    assert read_profile(path) == profile


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ('name = "x"\n[host]\ncores = "many"\n', "preset .*: host.cores"),
        ('name = "x"\nunverified = ["host.cores"]\n', "not set by the preset"),
        ('name = "x"\nunverified = "host.cores"\n', "list of keys"),
    ],
)
def test_bad_presets(tmp_path: Path, text: str, message: str) -> None:
    path: Path = tmp_path / "x.toml"
    path.write_text(text)
    with pytest.raises(ProfileError, match=message):
        load_preset(path)


def test_unknown_preset() -> None:
    with pytest.raises(ProfileError, match="unknown preset 'mars'"):
        load_preset("mars")
