# CLAUDE.md

Read at the start of every session. Keep it short: only what should shape
decisions in every session. Replace the parts in <angle brackets>, and add a
line whenever the agent gets something wrong twice.

## Project
ConvInstallerPy (or Conventionnal Installer Python project) is a python package project that would allow one to install, compile and have dynamic classes to run packages with difficult installation requirements.
Here, only VASP, LAMMPS (that can be installed with uMLFF) and CONQUEST would be included for the first version.

It can install it in two ways, using containers with sif files, dock files or install it directly on the machine/HPC.

The launcher classes like the vasp(), lammps() and conquest() needs to be able to create inputs and read outputs while being as much up to date as possible. To do so there needs to be a offline and online version. The online version could maybe check the vasp/lammps/conquest wiki (there is a NEED of security check to be sure the website is the good one in case it was pirated). And adapt the library of possible entries with their documentation that can be accessed using the hovering tool of VScode with it.

Spec, theory and validation documents live in docs/ (Quarto).

Priorities:
Correctness and good installation more than speed. Here we just need to install everything once.

## Done means
- `pixi run check` passes (ruff, mypy, pytest)
- `pixi run docs` renders without errors
- New behaviour has a test; new physics has a validation document in docs/validation/

## Conventions
- Fully document all functions, declare the type of all variables used in a function.
- Type-annotate all functions
- One commit per logical change; the message says why
- Add dependencies with `pixi add --pypi <package>` so they go in pyproject.toml

## Never
- Tune a constant or tolerance to make a test pass. Stop and report the discrepancy.
- Skip, delete or weaken a failing test
- Silence a ruff or mypy error with an ignore comment without saying why
- Never name a machine in the code: machine-specific values go in profiles, version-specific fixes in known-issue rules

## Stop and ask
- After three failed attempts at the same fix
- If the spec in docs/ looks wrong or incomplete
- Before changing a public function's signature
- If there are decisions that would change greatly possible results ask the user for him to be notified or choose if this decision is the one he would request from it.
