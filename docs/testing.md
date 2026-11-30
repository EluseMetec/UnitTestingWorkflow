# Testing and workflows

## Run locally on Windows

From the repository root in PowerShell with Python 3.13 installed, run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/run_tests.py
```

The script runs all unit and integration tests, preserves pytest's exit code, and writes `test-results/junit.xml`.

## GitHub Actions

CI runs on pull requests targeting `main`, pushes to `main`, pushes of tags matching `v*`, and manual dispatch. The Windows job uploads the JUnit XML as the `junit-results` artifact after pytest runs, including when tests fail. Use the **Windows tests** check when experimenting with required checks for pull requests.

The separate Release workflow also runs on `v*` tag pushes. It calls the CI workflow on the tagged revision and starts its publishing job only after validation succeeds. This gives each tag push two independent workflow runs. The publishing job creates a GitHub release for the existing tag and generates release notes. It requires the repository to allow Actions to publish releases.
