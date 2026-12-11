"""Build folders: backend choice, privileges, fallback, jobs, and snapshots.

Snapshot tests compare generated recipes with reference copies in
tests/fixtures/recipes/. A change of a generated recipe must be deliberate:
check the new output, then update the references with
CONVINSTALLER_UPDATE_SNAPSHOTS=1 pixi run test.
"""

import json
import os
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from convinstallerpy.build.codes.zeopp import VERSIONS, plan_zeopp
from convinstallerpy.build.generate import Generated, generate
from convinstallerpy.build.plan import GNU_TOOLCHAIN, BuildPlan
from convinstallerpy.machine.assemble import assemble_profile
from convinstallerpy.machine.profile import Profile

RECIPES: Path = Path(__file__).parent / "fixtures" / "recipes"
"""Reference copies of generated recipes."""


def _profile(
    machine_output: Callable[[str], str],
    stem: str,
    preset: str | None = None,
    **overrides: Any,
) -> Profile:
    """Profile assembled from a recorded probe output."""
    values: dict[str, Any] = {key.replace("__", "."): v for key, v in overrides.items()}
    profile: Profile = assemble_profile(
        machine_output(stem), preset=preset, overrides=values
    ).profile
    return profile


def test_zeopp_plan() -> None:
    plan: BuildPlan = plan_zeopp(GNU_TOOLCHAIN)
    assert plan.source.url.startswith("https://")
    assert len(plan.source.sha256) == 64
    assert json.loads(plan.to_json())["source"]["sha256"] == plan.source.sha256
    assert 'CXX="g++"' in plan.steps[0].commands[0]
    with pytest.raises(ValueError, match="known versions"):
        plan_zeopp(GNU_TOOLCHAIN, "9.9")
    assert set(VERSIONS) == {"0.3"}


def test_native_on_the_vm(tmp_path: Path, machine_output: Callable[[str], str]) -> None:
    profile: Profile = _profile(machine_output, "devvm", name="devvm")
    generated: Generated = generate("zeopp", profile, tmp_path)
    assert generated.backend == "native"
    assert generated.folder == tmp_path / "zeopp-0.3-native"
    # No Slurm on the VM: no job. fallback_to_container: the .def too.
    assert generated.files == [
        "build.sh",
        "zeopp.def",
        "profile.toml",
        "plan.json",
        "README.md",
    ]
    build: Path = generated.folder / "build.sh"
    assert build.stat().st_mode & 0o111
    text: str = build.read_text()
    assert 'PREFIX="${PREFIX:-$HOME/software/zeopp/0.3}"' in text
    assert 'export CXX="/usr/bin/g++"' in text
    assert "apt-get" not in text


def test_no_admin_and_missing_means_container(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(machine_output, "aicloud_login", "aicloud")
    generated: Generated = generate("zeopp", profile, tmp_path, backend="native")
    assert generated.backend == "apptainer"
    assert "No native build: missing" in generated.messages[0]
    assert "admin_privileges = false" in generated.messages[0]


def test_admin_installs_missing_packages(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(
        machine_output, "aicloud_login", "aicloud", host__admin_privileges=True
    )
    generated: Generated = generate("zeopp", profile, tmp_path, backend="native")
    assert generated.backend == "native"
    text: str = (generated.folder / "build.sh").read_text()
    assert "sudo apt-get install -y --no-install-recommends build-essential" in text
    assert 'export CXX="g++"' in text


def test_admin_without_apt_means_container(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(
        machine_output,
        "aicloud_login",
        "aicloud",
        host__admin_privileges=True,
        host__os_id="sles",
    )
    generated: Generated = generate("zeopp", profile, tmp_path, backend="native")
    assert generated.backend == "apptainer"
    assert "no package manager support for os 'sles'" in generated.messages[0]


def test_no_fallback_no_def(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(
        machine_output, "devvm", host__fallback_to_container=False
    )
    generated: Generated = generate("zeopp", profile, tmp_path)
    assert "zeopp.def" not in generated.files


def test_job_follows_the_profile(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(machine_output, "aicloud_login", "aicloud")
    generated: Generated = generate("zeopp", profile, tmp_path)
    job: str = (generated.folder / "build_job.sh").read_text()
    assert job.startswith("#!/usr/bin/bash -l\n")
    assert "#SBATCH --output=%x_%j.out" in job
    assert "#SBATCH --job-name=build_zeopp_0.3" in job
    assert "#SBATCH --partition=prioritized" in job
    assert "#SBATCH --qos=normal" in job
    assert "#SBATCH --account" not in job
    assert "srun singularity build --fakeroot --force" in job  # AI Cloud runtime
    assert any("--fakeroot" in message for message in generated.messages)
    profile.host.runtimes.fakeroot = "no"
    job = (generate("zeopp", profile, tmp_path).folder / "build_job.sh").read_text()
    assert "srun singularity build --force" in job


def test_unverified_values_are_listed(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(machine_output, "aicloud_login", "aicloud")
    generated: Generated = generate("zeopp", profile, tmp_path)
    assert any("container.bind_dirs" in message for message in generated.messages)
    readme: str = (generated.folder / "README.md").read_text()
    assert "container.bind_dirs" in readme


def test_unknown_code_or_backend(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="unknown code"):
        generate("gromacs", Profile(), tmp_path)
    with pytest.raises(ValueError, match="unknown backend"):
        generate("zeopp", Profile(), tmp_path, backend="conda")


def test_generated_scripts_are_valid_bash(
    tmp_path: Path, machine_output: Callable[[str], str]
) -> None:
    profile: Profile = _profile(
        machine_output, "biocloud_node02", "biocloud", host__tools__curl="8.5.0"
    )
    backend: str
    for backend in ("native", "apptainer", "docker"):
        generate("zeopp", profile, tmp_path, backend=backend)
    scripts: list[Path] = sorted(tmp_path.rglob("*.sh"))
    assert len(scripts) == 4  # native: build.sh + job; apptainer, docker: job
    script: Path
    for script in scripts:
        subprocess.run(["bash", "-n", str(script)], check=True)


@pytest.mark.parametrize(
    ("backend", "file"),
    [
        ("native", "build.sh"),
        ("native", "build_job.sh"),
        ("apptainer", "zeopp.def"),
        ("docker", "Dockerfile"),
    ],
)
def test_snapshots(
    tmp_path: Path, machine_output: Callable[[str], str], backend: str, file: str
) -> None:
    profile: Profile = _profile(
        machine_output, "biocloud_node02", "biocloud", host__tools__curl="8.5.0"
    )
    generated: Generated = generate("zeopp", profile, tmp_path, backend=backend)
    text: str = (generated.folder / file).read_text()
    reference: Path = RECIPES / f"zeopp_biocloud_node02_{backend}_{file}"
    if os.environ.get("CONVINSTALLER_UPDATE_SNAPSHOTS") == "1":
        reference.parent.mkdir(parents=True, exist_ok=True)
        reference.write_text(text)
    assert text == reference.read_text()
