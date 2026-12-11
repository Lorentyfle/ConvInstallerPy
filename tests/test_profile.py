"""Machine profiles: TOML round trip and strict checking of what is read."""

import tempfile
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from convinstallerpy.machine.profile import (
    SCHEMA_VERSION,
    Gpu,
    Partition,
    Profile,
    ProfileError,
    default_of,
    flatten,
    profile_from_dict,
    profile_from_flat,
    profile_keys,
    read_profile,
    write_profile,
)


def _example() -> Profile:
    """A profile with values in every kind of field."""
    profile: Profile = Profile(name="example")
    profile.host.cores = 192
    profile.host.cpu_flags = ["avx2", "avx512f"]
    profile.host.admin_privileges = True
    profile.host.compilers.family = "gnu"
    profile.host.compilers.fortran.command = "gfortran"
    profile.target.gpu = Gpu(vendor="nvidia", model="L40S", arch="sm_89")
    profile.scheduler.partitions = [
        Partition(name="prioritized", default=True, gres=["gpu:l40s:8"])
    ]
    profile.sources = {"target.gpu.arch": "preset:aicloud, unverified"}
    return profile


def test_default_round_trip(tmp_path: Path) -> None:
    path: Path = tmp_path / "profile.toml"
    write_profile(Profile(), path)
    assert read_profile(path) == Profile()


def test_round_trip(tmp_path: Path) -> None:
    path: Path = tmp_path / "profile.toml"
    write_profile(_example(), path)
    text: str = path.read_text()
    assert text.startswith("# Machine profile of ConvInstallerPy")
    assert read_profile(path) == _example()


# Any text in string fields survives writing and reading (quotes, newlines,
# non-ASCII, dots in [sources] keys).
@given(
    name=st.text(),
    model=st.text(),
    dirs=st.lists(st.text()),
    source_key=st.text(min_size=1),
    source=st.text(),
)
def test_round_trip_any_text(
    name: str, model: str, dirs: list[str], source_key: str, source: str
) -> None:
    profile: Profile = Profile(name=name)
    profile.host.cpu_model = model
    profile.container.bind_dirs = dirs
    profile.sources = {source_key: source}
    with tempfile.TemporaryDirectory() as folder:
        path: Path = Path(folder) / "profile.toml"
        write_profile(profile, path)
        assert read_profile(path) == profile


def test_flat_round_trip() -> None:
    profile: Profile = _example()
    flat: dict[str, Any] = flatten(profile)
    assert flat["target.gpu.arch"] == "sm_89"
    assert flat["host.compilers.fortran.command"] == "gfortran"
    assert flat["scheduler.partitions"][0]["gres"] == ["gpu:l40s:8"]
    assert "sources" not in flat
    assert profile_from_flat(flat, profile.sources) == profile


def test_profile_keys_are_the_leaves() -> None:
    keys: frozenset[str] = profile_keys()
    assert "host.admin_privileges" in keys
    assert "scheduler.partitions" in keys
    assert "host" not in keys
    assert default_of("host.fallback_to_container") is True
    with pytest.raises(ProfileError, match="unknown key"):
        default_of("host.nothing")


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({"host": {"core": 8}}, "unknown key host.core"),
        ({"colour": "blue"}, "unknown key colour"),
        ({"host": {"cores": "8"}}, "host.cores: expected int"),
        ({"host": {"cores": True}}, "host.cores: expected int"),
        ({"host": {"admin_privileges": 1}}, "expected bool"),
        ({"host": {"cpu_flags": "avx2"}}, "expected a list"),
        ({"host": {"cpu_flags": [2]}}, r"host.cpu_flags\[\]: expected str"),
        ({"host": 3}, "host: expected a table"),
        ({"target": {"gpu": {"vendor": "intel"}}}, "allowed values"),
        ({"host": {"runtimes": {"fakeroot": "maybe"}}}, "allowed values"),
        ({"scheduler": {"partitions": [{"name": "a", "gpus": 2}]}}, "unknown key"),
        ({"sources": {"a": 1}}, "sources.a: expected str"),
        ({"schema_version": SCHEMA_VERSION + 1}, "schema_version"),
    ],
)
def test_strict_checking(data: dict[str, Any], message: str) -> None:
    with pytest.raises(ProfileError, match=message):
        profile_from_dict(data)


def test_read_error_names_the_file(tmp_path: Path) -> None:
    path: Path = tmp_path / "bad.toml"
    path.write_text('[host]\nos = "ubuntu"\n')
    with pytest.raises(ProfileError, match=r"bad\.toml: unknown key host\.os"):
        read_profile(path)


def test_flat_value_under_a_value_is_an_error() -> None:
    with pytest.raises(ProfileError, match="is a value"):
        profile_from_flat({"name": "a", "name.x": "b"}, {})
