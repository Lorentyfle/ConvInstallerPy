"""Zeo++: pore analysis of porous materials, the pipeline's test code.

C++ only (bundled Voro++), builds in minutes and ships reference results
(UNITTEST/), so it checks every step of the installer quickly. See
docs/spec/recipes-and-backends.qmd.
"""

from convinstallerpy.build.plan import (
    BuildPlan,
    JobResources,
    Source,
    Step,
    Toolchain,
)

VERSIONS: dict[str, Source] = {
    "0.3": Source(
        # The site links it over plain HTTP and gives no checksum: HTTPS, and
        # the SHA-256 of the tarball downloaded on 2026-12-11.
        url="https://www.zeoplusplus.org/zeo++-0.3.tar.gz",
        sha256="a3db73ad8a1a9ded6899d86fce5297b7c62e4ed88c8fa6a3e887b71daba9faac",
        filename="zeo++-0.3.tar.gz",
        folder="zeo++-0.3",
    ),
}
"""Known versions and their pinned sources."""

DEFAULT_VERSION: str = "0.3"


def plan_zeopp(toolchain: Toolchain, version: str = DEFAULT_VERSION) -> BuildPlan:
    """Build plan of Zeo++.

    Args:
        toolchain: Compilers to use (only the C++ one is needed).
        version: Zeo++ version, one of VERSIONS.

    Returns:
        The plan.

    Raises:
        ValueError: Unknown version.
    """
    if version not in VERSIONS:
        raise ValueError(f"Zeo++ {version}: known versions are {sorted(VERSIONS)}")
    cxx: str = toolchain.cxx
    plan: BuildPlan = BuildPlan(
        code="zeopp",
        name="Zeo++",
        version=version,
        source=VERSIONS[version],
        toolchain=toolchain,
        apt_packages=("build-essential", "ca-certificates", "curl"),
        requires=(
            "host.compilers.cxx.command",
            "host.tools.make",
            "host.tools.curl",
        ),
        steps=(
            # Both Makefiles hard-code g++: the compiler is given to make.
            Step("Voro++ (bundled)", (f'make -C voro++/src -j "$JOBS" CXX="{cxx}"',)),
            # Zeo++'s Makefile calls its C++ compiler CC.
            Step("Zeo++", (f'make -j "$JOBS" CC="{cxx}"',)),
            Step(
                "Install",
                (
                    'mkdir -p "$PREFIX/bin"',
                    'install -m 0755 network "$PREFIX/bin/network"',
                ),
            ),
        ),
        checks=(
            Step(
                "Check against the reference results of the sources",
                (
                    'check_dir="$(mktemp -d)"',
                    'cp UNITTEST/EDI.cssr UNITTEST/EDI.chan "$check_dir/"',
                    'mv "$check_dir/EDI.chan" "$check_dir/EDI.chan.reference"',
                    '(cd "$check_dir" && "$PREFIX/bin/network" -ha -chan 1.5 EDI.cssr)',
                    'diff "$check_dir/EDI.chan.reference" "$check_dir/EDI.chan"',
                    'rm -rf "$check_dir"',
                    'echo "Zeo++ reproduces UNITTEST/EDI.chan"',
                ),
            ),
        ),
        smoke_test=("network 2>&1 | grep -q 'Network commandline invocation'",),
        binaries=("network",),
        resources=JobResources(time="00:30:00", mem="4G", cpus=2),
        notes=(
            "Upstream compiler flags are kept: -O3 for Voro++, -g without "
            "optimisation for Zeo++.",
            "UNITTEST/EDI.res of the sources disagrees with this build in its "
            "third column (4.48031 vs 4.88186, also with gcc 7) and with its own "
            "EDI.chan: it is not used as a check (docs/validation/zeopp.qmd).",
        ),
    )
    return plan
