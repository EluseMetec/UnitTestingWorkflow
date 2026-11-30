# Library CI and Quality Assurance PoC

This Python library models a few object-oriented automation components so the team can experiment with pull requests, reviews, required checks, and releases. It runs without PLC hardware or runtime services.

## Repository layout

| Path | Purpose |
| --- | --- |
| `automation_library/` | Production classes and public imports |
| `tests/unit/` | Class, inheritance, boundary, invalid input, state, and regression tests |
| `tests/integration/` | Tests that combine the library classes |
| `scripts/` | Shared local and CI test entry point |
| `.github/workflows/` | Windows CI and tag-gated release workflows |
| `.github/pull_request_template.md` | Review and verification prompts |
| `docs/` | Local test and workflow instructions |

## Behavior

- Axes start disabled. An error blocks enabling and motion. Reset clears the error and returns the axis to disabled while retaining position.
- An enabled `PositionAxis` applies a new position immediately and an enabled `GearAxis` takes an explicit master position and multiplies it by a fixed, nonzero ratio.
- `Scalar` maps a closed input interval linearly to a configurable output interval, including descending and constant outputs. Inputs outside the interval raise an error.
- Numeric inputs use finite Python floats. Scalar input spans and computed gear positions must also be finite.

See [local testing and GitHub workflows](docs/testing.md) for the commands and release behavior.
