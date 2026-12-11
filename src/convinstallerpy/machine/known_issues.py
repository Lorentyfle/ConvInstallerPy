"""Known-issue rules: fixes tied to software versions, applied to profiles.

The rules are data (known_issues.toml, see docs/spec/known-issues.qmd). A rule
whose "when" conditions hold writes its "set" values into the profile, unless
the user set them. Rules are applied when a profile is assembled, whatever
code is built later: their "codes" only say which codes are known to be
affected.
"""

import tomllib
from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass
from importlib.resources import files
from typing import Any

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

from convinstallerpy.machine.profile import (
    FlatProfile,
    Profile,
    ProfileError,
    flatten,
    profile_keys,
)

RULES_FILE: str = "known_issues.toml"
"""Rules shipped with the package."""

_OPERATORS: tuple[str, ...] = ("==", "!=", ">=", "<=", "~=", ">", "<")
"""Starts of a version condition."""

_RULE_KEYS: frozenset[str] = frozenset(
    ("id", "when", "set", "codes", "reason", "seen_on")
)
"""Keys a rule may have."""


@dataclass(frozen=True)
class Rule:
    """One known issue and its fix."""

    id: str
    when: Mapping[str, Any]
    """Conditions on profile values, by dotted key."""

    changes: Mapping[str, Any]
    """Values written when the conditions hold ("set" in the file)."""

    codes: tuple[str, ...]
    reason: str
    seen_on: str

    def matches(self, values: Mapping[str, Any]) -> bool:
        """Whether every condition holds for these profile values.

        Args:
            values: Profile values by dotted key.

        Returns:
            True if all conditions hold.
        """
        key: str
        expected: Any
        for key, expected in self.when.items():
            if not condition_holds(expected, values.get(key)):
                return False
        return True


def condition_holds(expected: Any, actual: Any) -> bool:
    """Whether one condition of a rule holds.

    Args:
        expected: The condition: a version specifier string like ">=6.4,<6.5",
            or a value that must be equal.
        actual: The profile value.

    Returns:
        True if the condition holds. A version condition on a value that is not
        a version (e.g. "") does not hold.
    """
    if isinstance(expected, str) and expected.startswith(_OPERATORS):
        if not isinstance(actual, str):
            return False
        numeric: str = ""
        character: str
        for character in actual.strip():
            if not (character.isdigit() or character == "."):
                break
            numeric += character
        try:
            version: Version = Version(numeric.rstrip("."))
        except InvalidVersion:
            return False
        holds: bool = version in SpecifierSet(expected)
        return holds
    equal: bool = expected == actual and type(expected) is type(actual)
    return equal


def load_rules(text: str | None = None) -> list[Rule]:
    """Read and check known-issue rules.

    Args:
        text: TOML text of the rules; None reads the rules of the package.

    Returns:
        The rules, in file order.

    Raises:
        ProfileError: A rule has an unknown field, a duplicate id, a key that
            is not in the profile schema, or a bad version specifier.
    """
    if text is None:
        text = files("convinstallerpy.machine").joinpath(RULES_FILE).read_text("utf-8")
    data: dict[str, Any] = tomllib.loads(text)
    keys: frozenset[str] = profile_keys()
    rules: list[Rule] = []
    seen: set[str] = set()
    entry: Any
    for entry in data.get("rule", []):
        unknown: set[str] = set(entry) - _RULE_KEYS
        if unknown:
            raise ProfileError(
                f"known issue {entry.get('id')}: unknown {sorted(unknown)}"
            )
        rule: Rule = Rule(
            id=str(entry["id"]),
            when=dict(entry["when"]),
            changes=dict(entry["set"]),
            codes=tuple(entry.get("codes", ())),
            reason=str(entry.get("reason", "")),
            seen_on=str(entry.get("seen_on", "")),
        )
        if rule.id in seen:
            raise ProfileError(f"known issue {rule.id}: duplicate id")
        seen.add(rule.id)
        key: str
        for key in [*rule.when, *rule.changes]:
            if key not in keys:
                raise ProfileError(f"known issue {rule.id}: unknown key {key}")
        condition: Any
        for condition in rule.when.values():
            if isinstance(condition, str) and condition.startswith(_OPERATORS):
                try:
                    SpecifierSet(condition)
                except InvalidSpecifier as error:
                    raise ProfileError(
                        f"known issue {rule.id}: bad version condition {condition!r}"
                    ) from error
        rules.append(rule)
    return rules


def apply_rules(
    values: MutableMapping[str, Any],
    sources: MutableMapping[str, str],
    rules: list[Rule],
    protected: frozenset[str] = frozenset(),
) -> list[str]:
    """Apply the rules whose conditions hold, in order.

    Args:
        values: Profile values by dotted key, changed in place.
        sources: The [sources] table, changed in place.
        rules: Rules to try.
        protected: Keys set by the user: rules never change them.

    Returns:
        Ids of the rules that matched (even if all their keys were protected).
    """
    applied: list[str] = []
    rule: Rule
    for rule in rules:
        if not rule.matches(values):
            continue
        applied.append(rule.id)
        key: str
        value: Any
        for key, value in rule.changes.items():
            if key in protected:
                continue
            values[key] = value
            sources[key] = f"known-issue:{rule.id}"
    return applied


def check_profile(profile: Profile, rules: list[Rule] | None = None) -> list[str]:
    """Warnings for matching rules whose fixes the profile does not have.

    A profile edited by the user may undo a fix; it is still built as written,
    but the user is told.

    Args:
        profile: The profile.
        rules: Rules to check; None reads the rules of the package.

    Returns:
        One message per value that differs from what a matching rule sets.
    """
    if rules is None:
        rules = load_rules()
    values: FlatProfile = flatten(profile)
    warnings: list[str] = []
    rule: Rule
    for rule in rules:
        if not rule.matches(values):
            continue
        key: str
        value: Any
        for key, value in rule.changes.items():
            if values[key] != value:
                source: str = profile.sources.get(key, "default")
                warnings.append(
                    f"{key} = {values[key]!r} ({source}), but known issue "
                    f"{rule.id} sets {value!r}: {rule.reason}"
                )
    return warnings
