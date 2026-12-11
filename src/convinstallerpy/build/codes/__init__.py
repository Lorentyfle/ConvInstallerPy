"""Code recipes: one module per code, each giving a BuildPlan."""

from collections.abc import Callable

from convinstallerpy.build.codes.zeopp import DEFAULT_VERSION as ZEOPP_DEFAULT
from convinstallerpy.build.codes.zeopp import plan_zeopp
from convinstallerpy.build.plan import BuildPlan, Toolchain

PlanFunction = Callable[[Toolchain, str], BuildPlan]
"""Signature of a recipe: (toolchain, version) -> plan."""

CODES: dict[str, tuple[PlanFunction, str]] = {
    "zeopp": (plan_zeopp, ZEOPP_DEFAULT),
}
"""Recipes by code identifier, with their default version."""
