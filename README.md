# ConvInstallerPy

Install codes with difficult installation requirements on any machine:
VASP, LAMMPS (with machine-learned force fields such as MACE, Allegro and
NequIP) and CONQUEST in the first version.

A build starts from a **machine profile**: ConvInstallerPy detects what the
machine has (compilers, MPI, maths libraries, GPU, module system, scheduler),
writes it to an editable TOML file, and you check it. Ready-made profiles
exist for LUMI, AAU AI Cloud and BioCloud. From the profile it writes a build
recipe for one of four backends (Apptainer `.def`, Dockerfile, native build,
or a container stacked on an HPC site image), together with a Slurm job to run
the build. Nothing is built until you ask for it.

The specification lives in `docs/` (Quarto).

| Tool | What it checks | Run it with |
|---|---|---|
| [pytest](https://docs.pytest.org) + [hypothesis](https://hypothesis.readthedocs.io) | Does the code do what the tests say? | `pixi run test` |
| [ruff](https://docs.astral.sh/ruff) | Common mistakes and formatting | `pixi run lint` |
| [mypy](https://mypy.readthedocs.io) | Type annotations and interfaces | `pixi run typecheck` |
| [Quarto](https://quarto.org) | Spec and validation documents | `pixi run docs` |

`pixi run check` runs the first three. CI runs it, and renders `docs/`, on
every push.

## Getting started

Install [pixi](https://pixi.sh), clone the repository, then run
`pixi run check` and `pixi run docs`. Both should pass.

## Layout

```
pyproject.toml         package metadata, pixi environment and tasks, tool configuration
CLAUDE.md              instructions Claude Code reads at the start of every session
src/convinstallerpy/   the package
  machine/             probe script (collect_machine_info.sh), detection, profiles, presets
  build/               build plans, code recipes (codes/), templates, build folders
  cli.py               the convinstaller command (probe-script, detect, generate)
tests/                 pytest tests
  fixtures/machines/   probe outputs recorded on real machines (detection test inputs)
  fixtures/recipes/    reference copies of generated recipes (snapshot tests)
container/             Apptainer image of ConvInstallerPy itself (see container/READ_ME.txt)
docs/                  Quarto site: spec, theory, validation documents
```

## Adding dependencies

```bash
pixi add --pypi scipy            # a dependency of the package (goes in [project])
pixi add --pypi --feature dev pytest-cov   # a development tool
pixi add some-conda-package      # from conda-forge, e.g. compilers or non-Python libraries
```

## Using uv instead of pixi

The `[project]` table is standard, so `uv sync` and `uv run pytest` also work.
You don't get the pixi tasks or Quarto, so install Quarto yourself.

## Claude Code skills

`.claude/settings.json` enables the group's
[git plugin](https://github.com/tolborg-group/group-skills). Run
`pixi run setup-claude` once to install it, then `pixi run sync` to commit,
pull and push with Claude's help.
