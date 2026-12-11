"""Assemble a machine profile: defaults, preset, detection, rules, user.

The order and the conflict rule are those of docs/spec/machine-profile.qmd:
later sources override earlier ones, except that a preset's [target] value
is kept when the probe found another one (the probed node may not be the
target), and known-issue rules never override what the user set.
"""

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path
from typing import Any

from convinstallerpy.machine.detect import detect_from_text
from convinstallerpy.machine.known_issues import Rule, apply_rules, load_rules
from convinstallerpy.machine.profile import (
    FlatProfile,
    Profile,
    ProfileError,
    flatten,
    profile_from_dict,
    profile_from_flat,
    profile_keys,
)

UNVERIFIED: str = ", unverified"
"""Suffix of the source of a preset value nobody has checked on the machine."""

_GPU_PREFIX: str = "target.gpu."
"""Dotted prefix of the target GPU's values."""


@dataclass(frozen=True)
class Preset:
    """Values of a known machine that a probe cannot see."""

    name: str
    values: FlatProfile
    """Values by dotted key."""

    unverified: frozenset[str] = frozenset()
    """Keys whose value was not checked on the machine yet."""


@dataclass
class Assembly:
    """A profile assembled from its sources, and what happened on the way."""

    profile: Profile
    conflicts: list[str] = field(default_factory=list)
    """Values on which the preset and the probe disagree, and which was kept."""

    applied_rules: list[str] = field(default_factory=list)
    """Ids of the known-issue rules that matched."""

    @property
    def unverified(self) -> list[str]:
        """Keys whose value comes from a preset and was never checked.

        Returns:
            The keys, sorted.
        """
        keys: list[str] = sorted(
            key
            for key, source in self.profile.sources.items()
            if source.endswith(UNVERIFIED)
        )
        return keys


def available_presets() -> list[str]:
    """Names of the presets shipped with the package.

    Returns:
        The names, sorted.
    """
    folder: Traversable = files("convinstallerpy.machine").joinpath("presets")
    names: list[str] = sorted(
        entry.name.removesuffix(".toml")
        for entry in folder.iterdir()
        if entry.name.endswith(".toml")
    )
    return names


def load_preset(name_or_path: str | Path) -> Preset:
    """Read a preset: one shipped with the package, or a file of the user.

    Args:
        name_or_path: Name of a shipped preset, or path of a TOML file in the
            preset format (a partial profile, plus an optional "unverified"
            list of dotted keys).

    Returns:
        The preset, checked against the profile schema.

    Raises:
        ProfileError: Unknown preset, or a preset that does not follow the
            schema.
    """
    text: str
    path: Path = Path(name_or_path)
    if path.suffix == ".toml" or path.exists():
        text = path.read_text(encoding="utf-8")
    elif str(name_or_path) in available_presets():
        text = (
            files("convinstallerpy.machine")
            .joinpath("presets", f"{name_or_path}.toml")
            .read_text(encoding="utf-8")
        )
    else:
        raise ProfileError(
            f"unknown preset {name_or_path!r}: shipped presets are "
            f"{available_presets()}, or give the path of a .toml file"
        )
    data: dict[str, Any] = tomllib.loads(text)
    unverified: Any = data.pop("unverified", [])
    if not isinstance(unverified, list) or not all(
        isinstance(key, str) for key in unverified
    ):
        raise ProfileError(f"preset {name_or_path}: unverified must be a list of keys")
    try:
        values: FlatProfile = _set_values(profile_from_dict(data), data)
    except ProfileError as error:
        raise ProfileError(f"preset {name_or_path}: {error}") from error
    unknown: list[str] = [key for key in unverified if key not in values]
    if unknown:
        raise ProfileError(
            f"preset {name_or_path}: unverified key {unknown[0]} is not set "
            "by the preset"
        )
    name: str = str(data.get("name", path.stem))
    preset: Preset = Preset(name=name, values=values, unverified=frozenset(unverified))
    return preset


def assemble_profile(
    probe_text: str | None = None,
    preset: str | Path | Preset | None = None,
    overrides: Mapping[str, Any] | None = None,
    rules: list[Rule] | None = None,
) -> Assembly:
    """Build a profile from a preset, a probe output and the user's values.

    Args:
        probe_text: Output of collect_machine_info.sh, or None (preset only).
        preset: Preset name, path or object, or None.
        overrides: Values set by the user, by dotted key (e.g.
            {"host.admin_privileges": True}); rules never change them.
        rules: Known-issue rules; None reads those of the package.

    Returns:
        The checked profile, with the conflicts and the rules that matched.

    Raises:
        ProfileError: An override key is not in the schema, or a value does
            not fit it.
    """
    values: FlatProfile = flatten(Profile())
    sources: dict[str, str] = {}
    conflicts: list[str] = []
    preset_object: Preset | None = None
    if isinstance(preset, Preset):
        preset_object = preset
    elif preset is not None:
        preset_object = load_preset(preset)
    key: str
    value: Any
    if preset_object is not None:
        for key, value in preset_object.values.items():
            values[key] = value
            unverified: str = UNVERIFIED if key in preset_object.unverified else ""
            sources[key] = f"preset:{preset_object.name}{unverified}"
    if probe_text is not None:
        detected: FlatProfile = detect_from_text(probe_text)
        gpu_conflict: str | None = _gpu_conflict(values, sources, detected)
        if gpu_conflict is not None:
            conflicts.append(gpu_conflict)
            detected = {
                key: value
                for key, value in detected.items()
                if not key.startswith(_GPU_PREFIX)
            }
        for key, value in detected.items():
            from_preset: bool = sources.get(key, "").startswith("preset:")
            if from_preset and values[key] != value:
                keep_preset: bool = key.startswith("target.")
                kept: Any = values[key] if keep_preset else value
                conflicts.append(
                    f"{key}: {sources[key]} says {values[key]!r}, the probe found "
                    f"{value!r}; kept {kept!r}"
                )
                if keep_preset:
                    continue
            values[key] = value
            sources[key] = "detected"
    user: Mapping[str, Any] = overrides or {}
    keys: frozenset[str] = profile_keys()
    for key in user:
        if key not in keys:
            raise ProfileError(f"unknown key {key}")
    applied: list[str] = apply_rules(
        values,
        sources,
        load_rules() if rules is None else rules,
        protected=frozenset(user),
    )
    for key, value in user.items():
        values[key] = value
        sources[key] = "user"
    if preset_object is not None and "name" not in user and "name" not in sources:
        values["name"] = preset_object.name
        sources["name"] = f"preset:{preset_object.name}"
    profile: Profile = profile_from_flat(values, sources)
    assembly: Assembly = Assembly(
        profile=profile, conflicts=conflicts, applied_rules=applied
    )
    return assembly


def _gpu_conflict(
    values: FlatProfile, sources: Mapping[str, str], detected: FlatProfile
) -> str | None:
    """Whether the probe found another GPU than the preset's target GPU.

    The target GPU is one unit: mixing the preset's architecture with the
    model or driver of another GPU would describe no real GPU. So when they
    differ, the preset's GPU is kept whole (another GPU type is another
    build) and every GPU value of the probe is dropped.

    Args:
        values: Values so far (defaults and preset).
        sources: Their sources.
        detected: Values found by the probe.

    Returns:
        The conflict message, or None if the GPUs agree or one side has none.
    """
    identity: tuple[str, ...] = ("vendor", "model", "arch")
    preset_gpu: dict[str, Any] = {
        name: values[_GPU_PREFIX + name]
        for name in identity
        if sources.get(_GPU_PREFIX + name, "").startswith("preset:")
    }
    probe_gpu: dict[str, Any] = {
        name: detected[_GPU_PREFIX + name]
        for name in identity
        if _GPU_PREFIX + name in detected
    }
    shared: list[str] = [name for name in preset_gpu if name in probe_gpu]
    if not shared or all(preset_gpu[name] == probe_gpu[name] for name in shared):
        return None
    source: str = sources[_GPU_PREFIX + shared[0]]
    message: str = (
        f"target GPU: {source} says {preset_gpu}, the probe found {probe_gpu}; "
        "kept the preset's GPU (another GPU type is another build)"
    )
    return message


def _set_values(profile: Profile, data: Mapping[str, Any]) -> FlatProfile:
    """Values of a checked profile that its source data actually set.

    Args:
        profile: Profile built (and checked) from data.
        data: Nested mapping the profile came from.

    Returns:
        Only the dotted keys present in data, with their checked values.
    """
    all_values: FlatProfile = flatten(profile)
    given: FlatProfile = {}
    _collect_keys(data, "", given)
    values: FlatProfile = {key: all_values[key] for key in given if key in all_values}
    return values


def _collect_keys(data: Mapping[str, Any], prefix: str, keys: FlatProfile) -> None:
    """Dotted keys of the leaves of a nested mapping.

    Args:
        data: Nested mapping.
        prefix: Dotted prefix ("" at the top).
        keys: Mapping filled with key -> leaf value.
    """
    key: str
    value: Any
    for key, value in data.items():
        if key in ("sources", "schema_version") and not prefix:
            continue
        if isinstance(value, Mapping):
            _collect_keys(value, f"{prefix}{key}.", keys)
        else:
            keys[f"{prefix}{key}"] = value
