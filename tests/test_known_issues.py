"""Known-issue rules: matching, applying without overriding the user, checking."""

from typing import Any

import pytest

from convinstallerpy.machine.known_issues import (
    Rule,
    apply_rules,
    check_profile,
    condition_holds,
    load_rules,
)
from convinstallerpy.machine.profile import (
    FlatProfile,
    Profile,
    ProfileError,
    flatten,
)


def _amd(runtime_version: str) -> FlatProfile:
    """Default profile values with an AMD target GPU."""
    values: FlatProfile = flatten(Profile())
    values["target.gpu.vendor"] = "amd"
    values["target.gpu.runtime_version"] = runtime_version
    return values


def test_package_rules_load() -> None:
    rules: list[Rule] = load_rules()
    ids: list[str] = [rule.id for rule in rules]
    assert "rocm-6.4.2-lld-segfault" in ids
    assert all(rule.reason for rule in rules)


@pytest.mark.parametrize(
    ("expected", "actual", "holds"),
    [
        ("==6.4.2", "6.4.2", True),
        ("==6.4.2", "6.4.2-120", True),  # build suffix of /opt/rocm/.info/version
        ("==6.4.2", "6.4.3", False),
        (">=6.4,<6.5", "6.4.3", True),
        (">=6.4,<6.5", "6.5.0", False),
        ("==6.4.2", "", False),  # not a version: the condition does not hold
        ("==6.4.2", None, False),
        ("amd", "amd", True),
        ("amd", "nvidia", False),
        (False, False, True),
        (False, 0, False),  # same value, other type
    ],
)
def test_conditions(expected: Any, actual: Any, holds: bool) -> None:
    assert condition_holds(expected, actual) is holds


def test_rocm_642_gets_bfd_linker() -> None:
    values: FlatProfile = _amd("6.4.2")
    sources: dict[str, str] = {}
    applied: list[str] = apply_rules(values, sources, load_rules())
    assert "rocm-6.4.2-lld-segfault" in applied
    assert "rocm-6.4-no-cupy-wheel" in applied
    assert values["build.linker"] == "bfd"
    assert values["build.cupy_from_source"] is True
    assert sources["build.linker"] == "known-issue:rocm-6.4.2-lld-segfault"


def test_other_versions_and_vendors_untouched() -> None:
    values: FlatProfile = _amd("6.2.4")
    assert apply_rules(values, {}, load_rules()) == []
    nvidia: FlatProfile = flatten(Profile())
    nvidia["target.gpu.vendor"] = "nvidia"
    nvidia["target.gpu.runtime_version"] = "6.4.2"
    assert apply_rules(nvidia, {}, load_rules()) == []


def test_rule_never_overrides_the_user() -> None:
    values: FlatProfile = _amd("6.4.2")
    values["build.linker"] = "gold"
    sources: dict[str, str] = {"build.linker": "user"}
    apply_rules(values, sources, load_rules(), protected=frozenset({"build.linker"}))
    assert values["build.linker"] == "gold"
    assert sources["build.linker"] == "user"


def test_check_warns_when_a_fix_was_undone() -> None:
    profile: Profile = Profile()
    profile.target.gpu.vendor = "amd"
    profile.target.gpu.runtime_version = "6.4.2"
    profile.build.cupy_from_source = True
    profile.sources = {"build.linker": "user"}
    warnings: list[str] = check_profile(profile)
    assert len(warnings) == 1
    assert "build.linker = '' (user)" in warnings[0]
    assert "rocm-6.4.2-lld-segfault" in warnings[0]
    profile.build.linker = "bfd"
    assert check_profile(profile) == []


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (
            '[[rule]]\nid = "a"\nwhen = {}\nset = { "build.linkr" = "bfd" }',
            "unknown key",
        ),
        ('[[rule]]\nid = "a"\nwhen = { "x.y" = 1 }\nset = {}', "unknown key x.y"),
        ('[[rule]]\nid = "a"\nwhen = {}\nset = {}\ncolour = 1', "unknown"),
        (
            '[[rule]]\nid = "a"\nwhen = {}\nset = {}\n'
            '[[rule]]\nid = "a"\nwhen = {}\nset = {}',
            "duplicate id",
        ),
        (
            '[[rule]]\nid = "a"\nwhen = { "target.gpu.runtime_version" = "==6.4.2.x" }'
            "\nset = {}",
            "bad version condition",
        ),
    ],
)
def test_bad_rules_are_errors(text: str, message: str) -> None:
    with pytest.raises(ProfileError, match=message):
        load_rules(text)
