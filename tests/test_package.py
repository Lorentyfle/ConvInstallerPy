"""The package imports and reports the version of its metadata."""

from importlib.metadata import version

import convinstallerpy


# The version attribute must follow pyproject.toml, not a second hand-written copy.
def test_version_matches_metadata() -> None:
    assert convinstallerpy.__version__ == version("convinstallerpy")
